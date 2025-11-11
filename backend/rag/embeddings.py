"""
Embedding generation using sentence-transformers (local, FREE)
"""

import os
from typing import List
from sentence_transformers import SentenceTransformer
import numpy as np


class EmbeddingGenerator:
    def __init__(self):
        # Use all-MiniLM-L6-v2 - lightweight, fast, and FREE (384 dimensions)
        print("Loading local embedding model (all-MiniLM-L6-v2)...")
        self.model = SentenceTransformer('all-MiniLM-L6-v2')
        print("Embedding model loaded successfully!")

    def generate_embedding(self, text: str) -> List[float]:
        """Generate embedding for a single text"""
        try:
            embedding = self.model.encode(text, convert_to_numpy=True)
            # Pad to 1024 dimensions for Pinecone compatibility
            if len(embedding) < 1024:
                embedding = np.pad(embedding, (0, 1024 - len(embedding)), mode='constant')
            return embedding.tolist()[:1024]
        except Exception as e:
            print(f"Error generating embedding: {e}")
            return [0.0] * 1024

    def generate_embeddings(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings for multiple texts"""
        try:
            embeddings = self.model.encode(texts, convert_to_numpy=True)
            result = []
            for emb in embeddings:
                if len(emb) < 1024:
                    emb = np.pad(emb, (0, 1024 - len(emb)), mode='constant')
                result.append(emb.tolist()[:1024])
            return result
        except Exception as e:
            print(f"Error generating embeddings: {e}")
            return [[0.0] * 1024 for _ in texts]


embedding_generator = EmbeddingGenerator()
