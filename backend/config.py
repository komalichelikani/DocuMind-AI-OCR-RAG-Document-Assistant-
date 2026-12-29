import os
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    PROJECT_NAME: str = "DocuMind AI"
    
    # Paths (relative to backend root)
    BASE_DIR: str = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    UPLOAD_DIR: str = os.path.join(BASE_DIR, "uploads")
    FAISS_INDEX_DIR: str = os.path.join(BASE_DIR, "faiss_index_store")
    
    # Models & Connections
    OLLAMA_BASE_URL: str = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    DEFAULT_LLM_MODEL: str = os.getenv("DEFAULT_LLM_MODEL", "llama3.1")
    EMBEDDING_MODEL: str = "sentence-transformers/all-MiniLM-L6-v2"
    
    # Text Splitting
    CHUNK_SIZE: int = 500  # tokens/characters (we'll split by characters for PyMuPDF text)
    CHUNK_OVERLAP: int = 100
    
    # Retrieval
    TOP_K: int = 5

    class Config:
        env_prefix = "DOCUMIND_"

settings = Settings()

# Ensure standard directories are created immediately
os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
os.makedirs(settings.FAISS_INDEX_DIR, exist_ok=True)
