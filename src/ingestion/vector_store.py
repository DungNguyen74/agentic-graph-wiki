"""Persistent ChromaDB vector store backed by Gemini Embedding API."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from src.llm import GeminiClient
from src.schemas import DocumentChunk


class ChromaVectorStore:
    """Local persistent ChromaDB collection with hash-based incremental embedding."""

    COLLECTION_NAME = "repowiki_chunks"

    def __init__(self, persist_dir: Path, llm: GeminiClient) -> None:
        self.persist_dir = persist_dir
        self.llm = llm
        self._client = None
        self._collection = None

    def _get_collection(self):
        if self._collection is None:
            import chromadb

            self.persist_dir.mkdir(parents=True, exist_ok=True)
            self._client = chromadb.PersistentClient(path=str(self.persist_dir))
            self._collection = self._client.get_or_create_collection(
                name=self.COLLECTION_NAME,
                metadata={"hnsw:space": "cosine"},
            )
        return self._collection

    def upsert_chunks(self, chunks: list[DocumentChunk]) -> dict[str, int]:
        """Incrementally embed and upsert only new or modified chunks."""
        collection = self._get_collection()
        existing = collection.get(include=["metadatas"])
        existing_hashes: dict[str, str] = {}
        for cid, meta in zip(existing.get("ids", []), existing.get("metadatas", []) or []):
            if meta and "content_hash" in meta:
                existing_hashes[cid] = str(meta["content_hash"])

        current_ids = {c.chunk_id for c in chunks}
        stale_ids = [cid for cid in existing_hashes if cid not in current_ids]
        if stale_ids:
            collection.delete(ids=stale_ids)

        to_embed = [
            c for c in chunks if existing_hashes.get(c.chunk_id) != c.content_hash
        ]

        if to_embed:
            embeddings = self.llm.embed_texts(
                [c.text for c in to_embed],
                task_type="RETRIEVAL_DOCUMENT",
            )
            collection.upsert(
                ids=[c.chunk_id for c in to_embed],
                documents=[c.text for c in to_embed],
                embeddings=embeddings,
                metadatas=[
                    {
                        "source_file": c.source_file,
                        "category": c.category,
                        "title": c.title,
                        "heading_path": c.heading_path,
                        "content_hash": c.content_hash,
                    }
                    for c in to_embed
                ],
            )

        return {
            "total_chunks": len(chunks),
            "embedded_new_or_updated": len(to_embed),
            "skipped_cached": len(chunks) - len(to_embed),
            "deleted_stale": len(stale_ids),
        }

    def search(
        self,
        query: str,
        top_k: int = 5,
        category: str | None = None,
    ) -> list[dict[str, Any]]:
        """Semantic search returning chunks ranked by cosine similarity."""
        collection = self._get_collection()
        count = collection.count()
        if count == 0:
            return []

        query_emb = self.llm.embed_texts([query], task_type="RETRIEVAL_QUERY")[0]
        where = {"category": category} if category else None
        results = collection.query(
            query_embeddings=[query_emb],
            n_results=min(top_k, count),
            where=where,
            include=["documents", "metadatas", "distances"],
        )

        docs = (results.get("documents") or [[]])[0]
        metas = (results.get("metadatas") or [[]])[0]
        dists = (results.get("distances") or [[]])[0]
        ids = (results.get("ids") or [[]])[0]

        hits: list[dict[str, Any]] = []
        for cid, doc_text, meta, dist in zip(ids, docs, metas, dists):
            similarity = round(max(0.0, 1.0 - float(dist)), 4)
            hits.append(
                {
                    "chunk_id": cid,
                    "score": similarity,
                    "source_file": (meta or {}).get("source_file", ""),
                    "category": (meta or {}).get("category", ""),
                    "heading_path": (meta or {}).get("heading_path", ""),
                    "text": doc_text,
                }
            )
        return hits
