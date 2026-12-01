"""Unit tests for document loading and heading-aware Markdown chunking."""

from pathlib import Path

from src.config import PROJECT_ROOT
from src.ingestion.chunker import chunk_documents
from src.ingestion.loader import load_documents


def test_load_16_sample_documents():
    docs = load_documents(PROJECT_ROOT / "data_sample")
    assert len(docs) == 16
    categories = {d.category for d in docs}
    assert categories == {"architecture", "apis", "policies", "incidents"}
    assert all(len(d.file_hash) == 64 for d in docs)


def test_heading_aware_chunking_preserves_breadcrumbs():
    docs = load_documents(PROJECT_ROOT / "data_sample")
    chunks = chunk_documents(docs, max_chars=900)
    assert len(chunks) >= len(docs) * 2
    assert all(c.heading_path for c in chunks)
    assert all(c.source_file in c.text for c in chunks)
    # Ensure chunk IDs are strictly unique
    assert len({c.chunk_id for c in chunks}) == len(chunks)
