import logging
from langchain_huggingface import HuggingFaceEmbeddings
from backend.config import settings

logger = logging.getLogger("documind.embeddings")

class EmbedderManager:
    def __init__(self):
        self.embeddings = None
        try:
            logger.info(f"Loading embedding model: {settings.EMBEDDING_MODEL}")
            self.embeddings = HuggingFaceEmbeddings(
                model_name=settings.EMBEDDING_MODEL,
                model_kwargs={'device': 'cpu'}  # Can be changed to cuda or mps if available
            )
            logger.info("Embedding model loaded successfully.")
        except Exception as e:
            logger.critical(f"Failed to load embedding model: {e}")
            raise e

    def get_embeddings(self):
        return self.embeddings

# Create a singleton instance
embedder = EmbedderManager()
