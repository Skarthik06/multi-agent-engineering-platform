from sqlalchemy.orm import Session
from .embeddings import EmbeddingService
from ..db.models import VectorMemory
from typing import List, Dict, Any

class RetrievalService:
    def __init__(self, db: Session):
        self.db = db
        self.embedder = EmbeddingService()

    def search(self, query: str, k: int = 5, source_type: str = None) -> List[Dict[str, Any]]:
        """
        Semantic search for relevant chunks.
        """
        query_vector = self.embedder.get_embedding(query)
        
        # pgvector cosine distance operator
        search_query = self.db.query(VectorMemory).order_by(
            VectorMemory.embedding.cosine_distance(query_vector)
        )
        
        if source_type:
            search_query = search_query.filter(VectorMemory.source_type == source_type)
        
        results = search_query.limit(k).all()
        
        return [
            {
                "id": result.id,
                "text": result.chunk_text,
                "source": result.source_id,
                "metadata": result.metadata_json,
                "score": 0.0 # calculate if needed, distance is not returned directly in simple query
            }
            for result in results
        ]
