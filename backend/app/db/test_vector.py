from .base import engine, Base
from .models import VectorMemory
from sqlalchemy.orm import sessionmaker
from sqlalchemy import text
import random

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def test_vector_operation():
    print("Testing vector operations...", flush=True)
    
    # Create a dummy vector using standard library
    dummy_vector = [random.random() for _ in range(1536)]
    
    db = SessionLocal()
    try:
        # Create
        memory = VectorMemory(
            source_type="test",
            source_id="test_1",
            chunk_text="This is a test chunk.",
            embedding=dummy_vector,
            metadata_json={"test": True}
        )
        db.add(memory)
        db.commit()
        db.refresh(memory)
        print(f"Inserted vector with ID: {memory.id}", flush=True)

        # Query (simple fetch for now)
        fetched = db.query(VectorMemory).filter(VectorMemory.id == memory.id).first()
        if fetched:
            # Check if embedding matches (approx)
            print("Vector retrieved successfully.", flush=True)
            # Verify embedding length
            if len(fetched.embedding) == 1536:
                 print("Vector dimension matches (1536).", flush=True)
            else:
                 print(f"Vector dimension MISMATCH: {len(fetched.embedding)}", flush=True)
        else:
            print("Vector retrieval FAILED.", flush=True)

        # Clean up delete 
        db.delete(fetched)
        db.commit()
        print("Test data cleaned up.", flush=True)

    except Exception as e:
        print(f"Test failed: {e}", flush=True)
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    test_vector_operation()

