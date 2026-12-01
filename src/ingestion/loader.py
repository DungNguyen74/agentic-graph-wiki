"""Load Markdown and PDF technical documents from disk with SHA-256 content hashes."""

from __future__ import annotations

import hashlib
from dataclasses import dataclass
from pathlib import Path


@dataclass
class LoadedDocument:
    source_file: str  # Relative POSIX path, e.g. 'policies/11_policy_fraud_scoring.md'
    category: str     # Top-level subfolder name, e.g. 'policies'
    title: str
    text: str
    file_hash: str


def _sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _extract_title(text: str, fallback: str) -> str:
    for line in text.splitlines():
        stripped = line.strip()
        if stripped.startswith("# "):
            return stripped[2:].strip()
    return fallback


def _read_pdf(path: Path) -> str:
    from pypdf import PdfReader

    reader = PdfReader(str(path))
    pages = [page.extract_text() or "" for page in reader.pages]
    return "\n\n".join(pages).strip()


def load_documents(data_dir: Path) -> list[LoadedDocument]:
    """Recursively load all .md and .pdf documents under data_dir."""
    if not data_dir.exists():
        raise FileNotFoundError(f"Data directory not found: {data_dir}")

    docs: list[LoadedDocument] = []
    supported = {".md", ".markdown", ".pdf"}

    for path in sorted(data_dir.rglob("*")):
        if not path.is_file() or path.suffix.lower() not in supported:
            continue
        rel = path.relative_to(data_dir)
        rel_posix = rel.as_posix()
        category = rel.parts[0] if len(rel.parts) > 1 else "general"

        if path.suffix.lower() == ".pdf":
            text = _read_pdf(path)
        else:
            text = path.read_text(encoding="utf-8").strip()

        if not text:
            continue

        title = _extract_title(text, fallback=path.stem.replace("_", " ").title())
        docs.append(
            LoadedDocument(
                source_file=rel_posix,
                category=category,
                title=title,
                text=text,
                file_hash=_sha256(text),
            )
        )

    return docs
