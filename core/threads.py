import chromadb
import uuid
from datetime import datetime
from typing import List, Dict, Optional
from pathlib import Path
from app.config import get_settings
from core.memory import load_thread_messages, delete_thread_messages

settings = get_settings()

_client = chromadb.PersistentClient(
    path=str(Path(settings.chroma_persist_dir).resolve())
)

_collection = _client.get_or_create_collection(name="threads")


def create_thread(title: Optional[str] = None) -> Dict:
    thread_id = str(uuid.uuid4())
    now = datetime.utcnow().isoformat()
    title = title or f"Chat {now[:10]}"
    _collection.add(
        ids=[thread_id],
        documents=[title],
        metadatas=[{
            "title": title,
            "created_at": now,
            "updated_at": now,
            "message_count": "0",
        }],
        embeddings=[[0.0] * 384],
    )
    return {
        "thread_id": thread_id,
        "title": title,
        "created_at": now,
        "updated_at": now,
        "message_count": 0,
    }


def list_threads() -> List[Dict]:
    results = _collection.get(include=["documents", "metadatas"])
    if not results["ids"]:
        return []
    metadatas = results["metadatas"] or []
    threads = [
        {
            "thread_id": tid,
            "title": dict(meta)["title"],
            "created_at": dict(meta)["created_at"],
            "updated_at": dict(meta)["updated_at"],
            "message_count": int(dict(meta).get("message_count", 0)),
        }
        for tid, meta in zip(results["ids"], metadatas)
    ]
    return sorted(threads, key=lambda t: t["updated_at"], reverse=True)


def get_thread(thread_id: str) -> Optional[Dict]:
    result = _collection.get(ids=[thread_id], include=["metadatas"])
    if not result["ids"]:
        return None
    meta = dict(result["metadatas"][0]) if result["metadatas"] else {}
    return {
        "thread_id": thread_id,
        "title": meta.get("title", ""),
        "created_at": meta.get("created_at", ""),
        "updated_at": meta.get("updated_at", ""),
        "message_count": int(meta.get("message_count", 0)),
    }


def update_thread(thread_id: str, title: Optional[str] = None) -> Optional[Dict]:
    result = _collection.get(ids=[thread_id], include=["metadatas"])
    if not result["ids"] or not result["metadatas"]:
        return None
    meta = dict(result["metadatas"][0])  # copy to plain dict — fixes Pylance error
    if title:
        meta["title"] = title
    meta["updated_at"] = datetime.utcnow().isoformat()
    _collection.update(
        ids=[thread_id],
        metadatas=[meta],
        documents=[str(meta["title"])],
    )
    return get_thread(thread_id)


def increment_thread_message_count(thread_id: str) -> None:
    result = _collection.get(ids=[thread_id], include=["metadatas"])
    if not result["ids"] or not result["metadatas"]:
        return
    meta = dict(result["metadatas"][0])  # copy to plain dict — fixes Pylance error
    meta["message_count"] = str(int(meta.get("message_count", 0)) + 1)
    meta["updated_at"] = datetime.utcnow().isoformat()
    _collection.update(
        ids=[thread_id],
        metadatas=[meta],
        documents=[str(meta["title"])],
    )


def load_thread(thread_id: str) -> Optional[Dict]:
    thread = get_thread(thread_id)
    if not thread:
        return None
    thread["messages"] = load_thread_messages(thread_id)
    return thread


def delete_thread(thread_id: str) -> bool:
    result = _collection.get(ids=[thread_id])
    if not result["ids"]:
        return False
    _collection.delete(ids=[thread_id])
    delete_thread_messages(thread_id)
    return True