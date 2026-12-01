"""Heading-aware Markdown chunker preserving section breadcrumbs."""

from __future__ import annotations

import hashlib
import re

from src.ingestion.loader import LoadedDocument
from src.schemas import DocumentChunk

_HEADING_RE = re.compile(r"^(#{1,3})\s+(.+?)\s*$")


def _hash_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]


def _split_long_section(text: str, max_chars: int = 1200, overlap: int = 120) -> list[str]:
    """Split oversized sections along paragraph boundaries with light overlap."""
    if len(text) <= max_chars:
        return [text]

    paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
    pieces: list[str] = []
    current = ""

    for para in paragraphs:
        if not current:
            current = para
        elif len(current) + 2 + len(para) <= max_chars:
            current = f"{current}\n\n{para}"
        else:
            pieces.append(current)
            tail = current[-overlap:] if overlap > 0 and len(current) > overlap else ""
            current = f"{tail}\n\n{para}".strip() if tail else para

    if current:
        pieces.append(current)

    return pieces


def chunk_document(doc: LoadedDocument, max_chars: int = 1200) -> list[DocumentChunk]:
    """Split a document into heading-scoped chunks with breadcrumb metadata."""
    lines = doc.text.splitlines()
    heading_stack: dict[int, str] = {}
    sections: list[tuple[str, list[str]]] = []

    current_heading = doc.title
    buffer: list[str] = []

    def _flush() -> None:
        nonlocal buffer
        body = "\n".join(buffer).strip()
        if body:
            sections.append((current_heading, [body]))
        buffer = []

    for line in lines:
        match = _HEADING_RE.match(line)
        if match:
            _flush()
            level = len(match.group(1))
            heading_text = match.group(2).strip()
            heading_stack[level] = heading_text
            for deeper in list(heading_stack.keys()):
                if deeper > level:
                    del heading_stack[deeper]
            current_heading = " > ".join(
                heading_stack[k] for k in sorted(heading_stack.keys())
            )
        else:
            buffer.append(line)

    _flush()

    if not sections:
        sections = [(doc.title, [doc.text.strip()])]

    chunks: list[DocumentChunk] = []
    chunk_idx = 0
    for heading_path, body_parts in sections:
        section_text = "\n".join(body_parts).strip()
        if not section_text:
            continue

        for piece in _split_long_section(section_text, max_chars=max_chars):
            enriched_text = f"[{doc.source_file} | {heading_path}]\n{piece}"
            chunk_id = f"{doc.source_file}::c{chunk_idx:03d}"
            chunks.append(
                DocumentChunk(
                    chunk_id=chunk_id,
                    source_file=doc.source_file,
                    category=doc.category,
                    title=doc.title,
                    heading_path=heading_path,
                    text=enriched_text,
                    content_hash=_hash_text(enriched_text),
                    char_count=len(enriched_text),
                )
            )
            chunk_idx += 1

    return chunks


def chunk_documents(docs: list[LoadedDocument], max_chars: int = 1200) -> list[DocumentChunk]:
    """Chunk a list of loaded documents."""
    all_chunks: list[DocumentChunk] = []
    for doc in docs:
        all_chunks.extend(chunk_document(doc, max_chars=max_chars))
    return all_chunks
