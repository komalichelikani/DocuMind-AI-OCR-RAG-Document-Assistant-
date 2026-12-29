import os
import shutil
import logging
from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from backend.config import settings
from embeddings.embedder import embedder

logger = logging.getLogger("documind.vectordb")

# Word-count based splitter to approximate token counts without binary tokenizer compilation dependencies
text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=settings.CHUNK_SIZE,
    chunk_overlap=settings.CHUNK_OVERLAP,
    length_function=lambda x: len(x.split()),  # Count words as a proxy for tokens
    separators=["\n\n", "\n", " ", ""]
)

class FAISSDatabase:
    def __init__(self):
        self.embeddings = embedder.get_embeddings()
        self.index_path = settings.FAISS_INDEX_DIR
        self.db = None
        self.load_index()

    def load_index(self):
        """Loads the FAISS index from local storage if it exists."""
        # FAISS index directory must contain index.faiss and index.pkl
        faiss_file = os.path.join(self.index_path, "index.faiss")
        pkl_file = os.path.join(self.index_path, "index.pkl")
        
        if os.path.exists(faiss_file) and os.path.exists(pkl_file):
            try:
                logger.info(f"Loading existing FAISS index from {self.index_path}")
                self.db = FAISS.load_local(
                    self.index_path,
                    self.embeddings,
                    allow_dangerous_deserialization=True  # Required by LangChain to load local pickle index
                )
                logger.info("FAISS index loaded successfully.")
            except Exception as e:
                logger.error(f"Failed to load FAISS index: {e}. Starting with a clean index.")
                self.db = None
        else:
            logger.info("No existing FAISS index found. Starting fresh.")
            self.db = None

    def add_document(self, filename: str, extracted_data: dict):
        """
        Chunks the document text, generates embeddings,
        and adds them to the FAISS index.
        """
        raw_text = extracted_data["text"]
        pages = extracted_data["pages"]
        avg_confidence = extracted_data["avg_confidence"]
        
        documents = []
        
        for p in pages:
            page_text = p["text"]
            page_num = p["page_num"]
            page_conf = p["confidence"]
            page_method = p["method"]
            
            # Split the text of this specific page
            chunks = text_splitter.split_text(page_text)
            
            for idx, chunk in enumerate(chunks):
                doc = Document(
                    page_content=chunk,
                    metadata={
                        "source": filename,
                        "page": page_num,
                        "confidence": page_conf,
                        "method": page_method,
                        "chunk_index": idx,
                        "avg_doc_confidence": avg_confidence
                    }
                )
                documents.append(doc)
        
        if not documents:
            logger.warning(f"No text extracted or chunked for {filename}. Skipping vector DB write.")
            return 0
            
        logger.info(f"Adding {len(documents)} chunks to FAISS index for {filename}")
        
        if self.db is None:
            # Create a new index
            self.db = FAISS.from_documents(documents, self.embeddings)
        else:
            # Add to existing index
            self.db.add_documents(documents)
            
        # Save updated index to disk
        self.db.save_local(self.index_path)
        logger.info(f"FAISS index saved to {self.index_path}")
        return len(documents)

    def search(self, query: str, k: int = 5):
        """Performs similarity search and returns documents with raw L2 distances."""
        if self.db is None:
            logger.warning("Search requested on empty or uninitialized FAISS database.")
            return []
            
        # similarity_search_with_score returns a list of tuples: (Document, score)
        # Note: FAISS score is L2 distance, where 0.0 is exact match (smaller is better)
        results = self.db.similarity_search_with_score(query, k=k)
        return results

    def clear(self):
        """Clears the FAISS index files on disk and resets internal state."""
        self.db = None
        if os.path.exists(self.index_path):
            try:
                shutil.rmtree(self.index_path)
                os.makedirs(self.index_path, exist_ok=True)
                logger.info("Cleared local FAISS store and recreated empty index folder.")
            except Exception as e:
                logger.error(f"Error clearing FAISS directory: {e}")
                raise e
        logger.info("FAISS vector database cleared.")

# Singleton instance
faiss_db = FAISSDatabase()
