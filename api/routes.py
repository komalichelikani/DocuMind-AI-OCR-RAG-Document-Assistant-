import os
import time
import json
import logging
from typing import List, Optional
from fastapi import APIRouter, File, UploadFile, HTTPException, BackgroundTasks
from pydantic import BaseModel

from backend.config import settings
from ocr.ocr_engine import OCRPipeline
from ocr.preprocessor import clean_text
from vectordb.faiss_db import faiss_db
from llm.rag_chain import rag_orchestrator

logger = logging.getLogger("documind.api")
router = APIRouter()

# Initialize OCR pipeline
ocr_pipeline = OCRPipeline()

# Path for document catalog metadata
METADATA_FILE = os.path.join(settings.UPLOAD_DIR, "metadata.json")

def load_doc_metadata() -> dict:
    """Loads document upload history metadata."""
    if os.path.exists(METADATA_FILE):
        try:
            with open(METADATA_FILE, "r") as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Error loading metadata.json: {e}")
            return {}
    return {}

def save_doc_metadata(metadata: dict):
    """Saves document upload history metadata."""
    try:
        with open(METADATA_FILE, "w") as f:
            json.dump(metadata, f, indent=4)
    except Exception as e:
        logger.error(f"Error saving metadata.json: {e}")

class ChatRequest(BaseModel):
    query: str
    history: List[dict] = []  # List of {"role": "user"|"assistant", "content": "..."}
    model: Optional[str] = None
    # mode controls LLM behavior: 'conversational', 'grounded', or 'hybrid' (default)
    mode: Optional[str] = None

@router.post("/upload")
async def upload_documents(files: List[UploadFile] = File(...)):
    """
    Accepts multiple documents, saves them to disk, runs OCR,
    cleans text, chunks & indexes them into the FAISS vector database.
    """
    uploaded_results = []
    metadata_db = load_doc_metadata()
    
    for file in files:
        filename = file.filename
        file_path = os.path.join(settings.UPLOAD_DIR, filename)
        
        # Save file to disk
        try:
            with open(file_path, "wb") as f:
                f.write(await file.read())
            logger.info(f"File saved to {file_path}")
        except Exception as e:
            logger.error(f"Failed to write file {filename}: {e}")
            uploaded_results.append({
                "filename": filename,
                "status": "failed",
                "message": f"Write error: {str(e)}"
            })
            continue

        # Run OCR / Native text extraction
        try:
            extraction_start = time.time()
            extracted_data = ocr_pipeline.extract_text(file_path)
            extraction_time = time.time() - extraction_start
            
            # Clean extracted text page by page
            cleaned_pages = []
            for page in extracted_data["pages"]:
                cleaned_text = clean_text(page["text"])
                cleaned_pages.append({
                    "page_num": page["page_num"],
                    "text": cleaned_text,
                    "confidence": page["confidence"],
                    "method": page["method"]
                })
            
            # Assemble clean extracted data
            cleaned_extracted_data = {
                "text": "\n".join([p["text"] for p in cleaned_pages]),
                "pages": cleaned_pages,
                "avg_confidence": extracted_data["avg_confidence"]
            }
            
            # Add to FAISS Vector DB
            chunks_added = faiss_db.add_document(filename, cleaned_extracted_data)
            
            # Record metadata details
            file_size = os.path.getsize(file_path)
            doc_meta = {
                "filename": filename,
                "size_bytes": file_size,
                "page_count": len(cleaned_pages),
                "avg_confidence": extracted_data["avg_confidence"],
                "chunks_count": chunks_added,
                "extraction_time_sec": round(extraction_time, 2),
                "methods_used": list(set([p["method"] for p in cleaned_pages])),
                "uploaded_at": time.time()
            }
            
            metadata_db[filename] = doc_meta
            uploaded_results.append({
                "filename": filename,
                "status": "success",
                "page_count": doc_meta["page_count"],
                "avg_confidence": doc_meta["avg_confidence"],
                "chunks_count": doc_meta["chunks_count"]
            })
            
        except Exception as e:
            logger.error(f"Failed to process document {filename}: {e}")
            # Clean up the file if processing failed
            if os.path.exists(file_path):
                os.remove(file_path)
                
            uploaded_results.append({
                "filename": filename,
                "status": "failed",
                "message": f"Processing error: {str(e)}"
            })
            
    # Save the updated catalog file
    save_doc_metadata(metadata_db)
    
    return {
        "message": "Upload operations completed.",
        "results": uploaded_results
    }

@router.post("/chat")
async def chat_with_docs(request: ChatRequest):
    """
    RAG Chat endpoint. Searches FAISS, constructs context,
    queries local Ollama LLM, and returns the grounded answer.
    """
    if not request.query.strip():
        raise HTTPException(status_code=400, detail="Query cannot be empty.")
        
    result = await rag_orchestrator.answer_question(
        query=request.query,
        history=request.history,
        model=request.model,
        mode=request.mode
    )
    
    return result

@router.get("/documents")
async def get_uploaded_documents():
    """Lists all successfully uploaded and indexed documents."""
    metadata_db = load_doc_metadata()
    # Filter out any entries that might no longer exist in the uploads folder
    valid_docs = []
    changed = False
    
    for filename, info in list(metadata_db.items()):
        file_path = os.path.join(settings.UPLOAD_DIR, filename)
        if os.path.exists(file_path):
            valid_docs.append(info)
        else:
            # Clean up stale catalog entries
            metadata_db.pop(filename)
            changed = True
            
    if changed:
        save_doc_metadata(metadata_db)
        
    return valid_docs

@router.post("/clear")
async def clear_database():
    """Resets FAISS vector store, clears metadata, and empties uploads folder."""
    try:
        # 1. Clear FAISS index
        faiss_db.clear()
        
        # 2. Clear Uploads folder (except keeping uploads folder itself)
        for item in os.listdir(settings.UPLOAD_DIR):
            item_path = os.path.join(settings.UPLOAD_DIR, item)
            if os.path.isfile(item_path):
                os.remove(item_path)
            elif os.path.isdir(item_path):
                import shutil
                shutil.rmtree(item_path)
                
        # Recreate an empty metadata file
        save_doc_metadata({})
        
        return {"status": "success", "message": "Database and uploads successfully cleared."}
    except Exception as e:
        logger.error(f"Error clearing database: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to clear database: {str(e)}")

@router.get("/health")
async def get_health_status():
    """Checks system health and local Ollama connectivity."""
    ollama_connected = await rag_orchestrator.check_ollama_status()
    faiss_initialized = faiss_db.db is not None
    
    return {
        "status": "healthy",
        "vector_db_active": faiss_initialized,
        "ollama_connected": ollama_connected,
        "ollama_url": settings.OLLAMA_BASE_URL,
        "default_model": settings.DEFAULT_LLM_MODEL
    }
