import logging
from vectordb.faiss_db import faiss_db
from backend.config import settings

logger = logging.getLogger("documind.retriever")

def retrieve_context(query: str, k: int = None) -> list:
    """
    Retrieves the top-K relevant chunks for a user query from the FAISS database.
    Converts raw L2 distances to normalized similarity scores.
    """
    if k is None:
        k = settings.TOP_K

    logger.info(f"Retrieving top {k} chunks for query: '{query}'")
    raw_results = faiss_db.search(query, k=k)
    
    retrieved_chunks = []
    for doc, l2_distance in raw_results:
        # FAISS returns squared L2 distance (d^2) for normalized embedding vectors.
        # Cosine Similarity = 1 - (d^2 / 2)
        # We map this to a [0.0, 1.0] range
        try:
            cosine_similarity = 1.0 - (float(l2_distance) / 2.0)
            similarity_score = max(0.0, min(1.0, cosine_similarity))
        except Exception as e:
            logger.error(f"Error calculating similarity score: {e}")
            similarity_score = 0.5  # Fallback score if calculation error occurs
            
        retrieved_chunks.append({
            "content": doc.page_content,
            "source": doc.metadata.get("source", "Unknown"),
            "page": doc.metadata.get("page", 1),
            "confidence": doc.metadata.get("confidence", 1.0),
            "method": doc.metadata.get("method", "Native PDF"),
            "similarity_score": similarity_score
        })
        
    logger.info(f"Retrieved {len(retrieved_chunks)} matching chunks.")
    return retrieved_chunks
