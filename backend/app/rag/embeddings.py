import os
from typing import List
import openai
from langchain_google_genai import GoogleGenerativeAIEmbeddings

class EmbeddingService:
    def __init__(self):
        self.openai_key = os.getenv("OPENAI_API_KEY")
        self.google_key = os.getenv("GOOGLE_API_KEY")
        
        self.client = None
        self.provider = "mock"
        
        # Prioritize Google if User explicitly requested Gemini workflow
        # Or if only Google key is present
        if self.google_key:
            self.provider = "google"
            self.client = GoogleGenerativeAIEmbeddings(
                model="models/gemini-embedding-001",
                google_api_key=self.google_key,
                task_type="retrieval_document"
            )
            print("Using Gemini Embeddings (models/gemini-embedding-001).", flush=True)
        elif self.openai_key:
            self.provider = "openai"
            self.client = openai.OpenAI(api_key=self.openai_key)
            print("Using OpenAI Embeddings (text-embedding-3-small dim=768).", flush=True)
        else:
            print("WARNING: No API keys. using deterministic mock embeddings.", flush=True)

    def get_embedding(self, text: str) -> List[float]:
        """
        Generate embedding for a single string.
        Standardized to 768 dimensions.
        """
        if self.provider == "openai":
            try:
                response = self.client.embeddings.create(
                    input=text,
                    model="text-embedding-3-small",
                    dimensions=768
                )
                return response.data[0].embedding
            except Exception as e:
                print(f"OpenAI Embedding Error: {e}", flush=True)
                return self._get_mock_embedding(text)
        elif self.provider == "google":
            try:
                vec = self.client.embed_query(text)
                # gemini-embedding-001 returns 3072-dim; truncate to 768 for pgvector column
                return vec[:768]
            except Exception as e:
                print(f"Gemini Embedding Error: {e}", flush=True)
                return self._get_mock_embedding(text)
        else:
            return self._get_mock_embedding(text)

    def _get_mock_embedding(self, text: str) -> List[float]:
        """
        Deterministic mock embedding based on hash of text.
        Returns a 768-dimensional vector (Gemini default).
        """
        # Simple deterministic hash to vector
        import hashlib
        import random
        
        # Seed random with hash of text
        hash_object = hashlib.md5(text.encode())
        seed = int(hash_object.hexdigest(), 16)
        random.seed(seed)
        
        return [random.random() for _ in range(768)]
