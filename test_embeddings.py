
from app.rag.embeddings import EmbeddingService
import os

def test():
    print("Testing EmbeddingService...", flush=True)
    service = EmbeddingService()
    print(f"Provider: {service.provider}", flush=True)
    if service.provider == "mock":
        print("NOTE: Using Mock because no API keys found.", flush=True)
    
    vec = service.get_embedding("Hello world")
    print(f"Vector dim: {len(vec)}", flush=True)
    
    if len(vec) != 768:
        print(f"FAILURE: Expected 768, got {len(vec)}", flush=True)
        exit(1)
        
    print("Success.", flush=True)

if __name__ == "__main__":
    test()
