import chromadb
import uuid
from datetime import datetime
from typing import List, Dict, Optional
from pathlib import Path
from chromadb.types import Where
from app.config import get_settings
from core.embeddings import embed_text

settings = get_settings()

_client = chromadb.PersistentClient(
    path=str(Path(settings.chroma_persist_dir).resolve())
)

_collection = _client.get_or_create_collection(
    name="chat_memory",
    metadata={"hnsw:space": "cosine"},
)


def save_message(thread_id: str, role: str, content: str) -> str:
    msg_id = str(uuid.uuid4())
    _collection.add(
        ids=[msg_id],
        embeddings=[embed_text(content)],
        documents=[content],
        metadatas=[{
            "thread_id": thread_id,
            "role": role,
            "timestamp": datetime.utcnow().isoformat(),
        }],
    )
    return msg_id


def load_thread_messages(thread_id: str) -> List[Dict]:
    where: Where = {"thread_id": thread_id}
    results = _collection.get(
        where=where,
        include=["documents", "metadatas"],
    )
    ids       = results["ids"] or []
    documents = results["documents"] or []
    metadatas = results["metadatas"] or []

    if not ids:
        return []

    messages = [
        {
            "id": mid,
            "role": meta["role"],
            "content": doc,
            "timestamp": meta["timestamp"],
        }
        for mid, doc, meta in zip(ids, documents, metadatas)
    ]
    return sorted(messages, key=lambda m: m["timestamp"])


def search_memory(
    query: str,
    thread_id: Optional[str] = None,
    n_results: int = 5,
) -> List[Dict]:
    where: Optional[Where] = {"thread_id": thread_id} if thread_id else None
    results = _collection.query(
        query_embeddings=[embed_text(query)],
        n_results=n_results,
        where=where,
        include=["documents", "metadatas", "distances"],
    )
    ids       = results["ids"][0]       if results["ids"]       else []
    documents = results["documents"][0] if results["documents"] else []
    metadatas = results["metadatas"][0] if results["metadatas"] else []
    distances = results["distances"][0] if results["distances"] else []

    if not ids:
        return []

    return [
        {
            "id": mid,
            "role": meta["role"],
            "content": doc,
            "timestamp": meta["timestamp"],
            "relevance": round(1 - dist, 4),
        }
        for mid, doc, meta, dist in zip(ids, documents, metadatas, distances)
    ]


def delete_thread_messages(thread_id: str) -> int:
    where: Where = {"thread_id": thread_id}
    results = _collection.get(where=where)
    ids = results["ids"] or []
    if not ids:
        return 0
    _collection.delete(ids=ids)
    return len(ids)