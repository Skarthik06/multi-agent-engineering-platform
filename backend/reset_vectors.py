
from app.db.base import engine, Base
from app.db.models import VectorMemory
from sqlalchemy import text

def reset_vectors():
    print("Dropping vector_memory table...", flush=True)
    with engine.connect() as conn:
        conn.execute(text("DROP TABLE IF EXISTS vector_memory CASCADE"))
        conn.commit()
    
    print("Recreating vector_memory table...", flush=True)
    # create_all checks all tables, so we should be careful not to recreate others if they exist (it skips them).
    # But VectorMemory is now missing, so it will be created.
    Base.metadata.create_all(bind=engine)
    print("Done.", flush=True)

if __name__ == "__main__":
    reset_vectors()
