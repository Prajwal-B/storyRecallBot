import os
from typing import List, Dict, Any, Optional
import chromadb
from chromadb.config import Settings

from .schema import MemoryObject
from .encoder import generate_embedding

_DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "db")
_COLLECTION = "narrative_memory"

_client = chromadb.PersistentClient(path=_DB_PATH, settings=Settings(allow_reset=True))
_collection = _client.get_or_create_collection(name=_COLLECTION, metadata={"hnsw:space":"cosine"})

def add_memory(memory: MemoryObject) -> str:
    meta = memory.model_dump(exclude={"embedding"})

    cleaned_meta = {}
    for k, v in meta.items():
        if v is None:
            continue
        if isinstance(v, list):
            cleaned_meta[k] = ", ".join(map(str, v))
        elif isinstance(v, dict):
            cleaned_meta[k] = str(v)
        elif hasattr(v, "isoformat"):  # datetime
            cleaned_meta[k] = v.isoformat()
        else:
            cleaned_meta[k] = v

    _collection.add(
        ids=[memory.id],
        embeddings=[memory.embedding],
        documents=[memory.content_summary],
        metadatas=[cleaned_meta],
    )
    return memory.id


def upsert_story(title: str, content_summary: str, characters: List[str], key_events: List[str], themes: List[str],
                 setting: Optional[str] = None, importance_score: float = 0.5, extra: Optional[Dict[str, Any]] = None) -> MemoryObject:
    emb = generate_embedding(content_summary)
    mem = MemoryObject(
        title=title,
        content_summary=content_summary,
        characters=characters,
        key_events=key_events,
        themes=themes,
        setting=setting,
        importance_score=importance_score,
        embedding=emb,
        extra=extra or {},
    )
    add_memory(mem)
    return mem

def query_memories(query: str, top_k: int = 3) -> Dict[str, Any]:
    qvec = generate_embedding(query)
    res = _collection.query(query_embeddings=[qvec], n_results=top_k, include=["metadatas","documents","distances","embeddings"])
    return res

def bump_access_count(ids: List[str]):
    if not ids: 
        return
    res = _collection.get(ids=ids, include=["metadatas","documents","embeddings"])  # type: ignore
    for i, mid in enumerate(res.get("ids", [])):
        meta = res["metadatas"][i] or {}
        meta["access_count"] = int(meta.get("access_count", 0)) + 1
        doc = res["documents"][i]
        emb = res["embeddings"][i]
        _collection.delete(ids=[mid])
        _collection.add(ids=[mid], embeddings=[emb], documents=[doc], metadatas=[meta])

def reset_db():
    global _client, _collection
    _client.reset()