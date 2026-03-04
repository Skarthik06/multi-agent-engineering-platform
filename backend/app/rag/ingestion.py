from sqlalchemy.orm import Session
from .code_parser import CodeParser
from .embeddings import EmbeddingService
from ..db.models import VectorMemory
import os

class IngestionService:
    def __init__(self, db: Session):
        self.db = db
        self.parser = CodeParser()
        self.embedder = EmbeddingService()

    def ingest_file(self, file_path: str, content: str, source_type: str = "code"):
        """
        Ingests a single file: parses, embeds, and stores.
        """
        # specialized parsing based on extension
        extension = file_path.split('.')[-1]
        language_map = {
            "py": "python",
            "js": "javascript",
            "ts": "typescript",
            "go": "go",
            "md": "markdown" # if we had a markdown parser
        }
        language = language_map.get(extension, "text")

        chunks = self.parser.parse_file(content, language)
        
        for chunk in chunks:
            text_to_embed = f"{chunk['type']}: {chunk['name']}\n{chunk['content']}"
            embedding = self.embedder.get_embedding(text_to_embed)
            
            memory = VectorMemory(
                source_type=source_type,
                source_id=file_path,
                chunk_text=text_to_embed,
                embedding=embedding,
                metadata_json={
                    "start_line": chunk.get("start_line"),
                    "end_line": chunk.get("end_line"),
                    "name": chunk.get("name"),
                    "type": chunk.get("type")
                }
            )
            self.db.add(memory)
        
        self.db.commit()
        print(f"Ingested {file_path} with {len(chunks)} chunks.", flush=True)

    def ingest_directory(self, directory_path: str):
        """
        Walks a directory and ingests all supported files.
        """
        for root, _, files in os.walk(directory_path):
            for file in files:
                if file.endswith(('.py', '.js', '.ts', '.go', '.md')):
                     file_path = os.path.join(root, file)
                     try:
                         with open(file_path, 'r', encoding='utf-8') as f:
                             content = f.read()
                         self.ingest_file(file_path, content)
                     except Exception as e:
                         print(f"Failed to ingest {file_path}: {e}", flush=True)
