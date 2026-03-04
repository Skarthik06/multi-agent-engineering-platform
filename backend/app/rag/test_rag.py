from ..db.base import engine, Base
from ..db.models import VectorMemory
from sqlalchemy.orm import sessionmaker
from .ingestion import IngestionService
from .retrieval import RetrievalService
from .code_parser import CodeParser

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def test_rag_pipeline():
    print("Testing RAG pipeline...", flush=True)
    db = SessionLocal()
    
    try:
        # 1. Clean up old data
        db.query(VectorMemory).delete()
        db.commit()
        print("Cleaned up old vector data.", flush=True)

        # 2. Setup Ingestion
        ingestor = IngestionService(db)
        
        # 3. Create dummy python content
        dummy_code = """
def calculate_sum(a, b):
    \"\"\"Calculates sum of two numbers.\"\"\"
    return a + b

class Calculator:
    def multiply(self, a, b):
        return a * b
"""
        # 4. Ingest
        print("Ingesting dummy code...", flush=True)
        # We manually call parser to inspect chunks first
        parser = CodeParser()
        chunks = parser.parse_file(dummy_code, "python")
        print(f"Parsed {len(chunks)} chunks.", flush=True)
        for c in chunks:
            print(f" - Found {c['type']}: {c['name']}", flush=True)

        ingestor.ingest_file("dummy.py", dummy_code, source_type="code")
        
        # 5. Retrieval
        retriever = RetrievalService(db)
        print("Searching for 'sum'...", flush=True)
        results = retriever.search("sum")
        
        if results:
            print(f"Found {len(results)} results.", flush=True)
            print(f"Top result: {results[0]['text'][:50]}...", flush=True)
            if "calculate_sum" in results[0]['text']:
                print("SUCCESS: Retrieved specific function.", flush=True)
            else:
                print("WARNING: retrieved something else.", flush=True)
        else:
            print("FAILURE: No results found.", flush=True)

    except Exception as e:
        print(f"RAG Test Failed: {e}", flush=True)
        import traceback
        traceback.print_exc()
    finally:
        db.close()

if __name__ == "__main__":
    test_rag_pipeline()
