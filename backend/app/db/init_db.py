from .base import engine, Base, SessionLocal
from .models import *
from sqlalchemy import text
from pgvector.sqlalchemy import Vector
from ..auth import get_password_hash

def init_db():
    print("Creating all tables...", flush=True)
    Base.metadata.create_all(bind=engine)
    print("Tables created successfully.", flush=True)

    # Seed Admin User
    db = SessionLocal()
    if not db.query(User).filter(User.username == "admin").first():
        admin = User(
            username="admin",
            hashed_password=get_password_hash("admin123"),
            role="admin"
        )
        db.add(admin)
        db.commit()
        print("Admin user seeded.", flush=True)
    db.close()

    # Verify vector extension
    with engine.connect() as conn:
        result = conn.execute(text("SELECT 1 FROM pg_extension WHERE extname = 'vector'"))
        if result.scalar():
            print("pgvector extension is enabled.", flush=True)
        else:
            print("WARNING: pgvector extension is NOT enabled.", flush=True)

if __name__ == "__main__":
    init_db()
