from sentence_transformers import SentenceTransformer
from functools import lru_cache
from typing import List
import numpy as np

MODEL_NAME = "all-MiniLM-L6-v2"


@lru_cache()
def get_embedding_model() -> SentenceTransformer:
    """Load model once and reuse across the app."""
    return SentenceTransformer(MODEL_NAME)


def embed_text(text: str) -> List[float]:
    """Convert a single string to a vector."""
    model = get_embedding_model()
    return np.array(model.encode(text, convert_to_numpy=True)).tolist()


def embed_texts(texts: List[str]) -> List[List[float]]:
    """Convert a list of strings to vectors (batch)."""
    model = get_embedding_model()
    return np.array(model.encode(texts, convert_to_numpy=True)).tolist()