from __future__ import annotations

import chromadb

from backend.app.config import settings

_client: chromadb.ClientAPI | None = None
_COLLECTION_NAME = "pdf_library"


def get_chroma_client() -> chromadb.ClientAPI:
    global _client
    if _client is None:
        persist_dir = settings.chroma_persist_path()
        persist_dir.mkdir(parents=True, exist_ok=True)
        _client = chromadb.PersistentClient(path=str(persist_dir))
    return _client


def get_collection() -> chromadb.Collection:
    client = get_chroma_client()
    return client.get_or_create_collection(
        name=_COLLECTION_NAME,
        metadata={"hnsw:space": "cosine"},
    )


def add_chunks(
    chunk_ids: list[str],
    texts: list[str],
    embeddings: list[list[float]],
    metadatas: list[dict],
) -> None:
    collection = get_collection()
    batch_size = 500
    for i in range(0, len(chunk_ids), batch_size):
        end = min(i + batch_size, len(chunk_ids))
        collection.upsert(
            ids=chunk_ids[i:end],
            documents=texts[i:end],
            embeddings=embeddings[i:end],
            metadatas=metadatas[i:end],
        )


def delete_document_chunks(document_id: str) -> None:
    collection = get_collection()
    collection.delete(where={"document_id": document_id})


def query_chunks(
    query_embedding: list[float],
    n_results: int = 5,
) -> dict:
    collection = get_collection()
    if collection.count() == 0:
        return {"ids": [[]], "documents": [[]], "metadatas": [[]], "distances": [[]]}
    actual_n = min(n_results, collection.count())
    return collection.query(
        query_embeddings=[query_embedding],
        n_results=actual_n,
        include=["documents", "metadatas", "distances"],
    )


def get_document_count() -> int:
    collection = get_collection()
    return collection.count()


def reset_collection() -> None:
    client = get_chroma_client()
    try:
        client.delete_collection(_COLLECTION_NAME)
    except ValueError:
        pass
