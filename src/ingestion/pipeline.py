"""End-to-end Day 1 build pipeline: Load -> Chunk -> ChromaDB -> KG -> Auto-Wiki."""

from __future__ import annotations

from typing import Any

from src.config import Settings, get_settings
from src.graph.builder import KnowledgeGraphBuilder, save_graph
from src.graph.extractor import ExtractionCache, KnowledgeGraphExtractor
from src.ingestion.chunker import chunk_documents
from src.ingestion.loader import load_documents
from src.ingestion.vector_store import ChromaVectorStore
from src.llm import GeminiClient
from src.wiki.generator import AutoWikiGenerator


def run_build_pipeline(
    settings: Settings | None = None,
    llm: GeminiClient | None = None,
    force_extract: bool = False,
    skip_vector_store: bool = False,
    use_llm_wiki_synthesis: bool = True,
) -> dict[str, Any]:
    """Run the full offline indexing, Knowledge Graph extraction, and Auto-Wiki generation."""
    cfg = settings or get_settings()
    cfg.ensure_dirs()
    client = llm or GeminiClient(cfg)

    docs = load_documents(cfg.data_dir)
    chunks = chunk_documents(docs)

    vector_stats: dict[str, int] = {}
    if not skip_vector_store:
        store = ChromaVectorStore(cfg.chroma_dir, client)
        vector_stats = store.upsert_chunks(chunks)

    cache = ExtractionCache(cfg.cache_path)
    extractor = KnowledgeGraphExtractor(client, cache=cache)
    builder = KnowledgeGraphBuilder()

    cached_docs = 0
    extracted_docs = 0
    for doc in docs:
        extraction, was_cached = extractor.extract_document(doc, force=force_extract)
        if was_cached:
            cached_docs += 1
        else:
            extracted_docs += 1
        builder.add_extraction(doc.source_file, extraction)

    graph = builder.build()
    wiki_gen = AutoWikiGenerator(
        wiki_dir=cfg.wiki_dir,
        llm=client,
        cache=cache,
        use_llm_synthesis=use_llm_wiki_synthesis,
    )
    wiki_stats = wiki_gen.generate(graph)
    cache.save()

    usage_snapshot = client.tracker.snapshot()
    kg_meta = save_graph(
        graph,
        cfg.kg_path,
        metadata={
            "fast_model": cfg.gemini_fast_model,
            "embedding_model": cfg.gemini_embedding_model,
            "documents_indexed": len(docs),
            "chunks_indexed": len(chunks),
            "token_usage": usage_snapshot,
        },
    )

    return {
        "documents": len(docs),
        "chunks": len(chunks),
        "vector_store": vector_stats,
        "kg_extraction": {
            "extracted_via_llm": extracted_docs,
            "loaded_from_cache": cached_docs,
            "nodes": kg_meta["node_count"],
            "edges": kg_meta["edge_count"],
            "kg_path": str(cfg.kg_path),
        },
        "wiki": wiki_stats,
        "token_usage": usage_snapshot,
    }
