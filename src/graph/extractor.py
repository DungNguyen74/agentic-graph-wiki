"""LLM-powered structured Knowledge Graph extraction with SHA-256 incremental cache."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from src.ingestion.loader import LoadedDocument
from src.llm import GeminiClient
from src.schemas import DocumentExtraction

EXTRACTION_SYSTEM_PROMPT = """You are a principal software architect extracting a compact, high-precision technical Knowledge Graph.

Rules:
1. Extract ONLY concrete technical entities explicitly named in the document:
   - MODULE (services, middleware, workers, queues)
   - API (exact HTTP method + path like 'POST /v2/charges')
   - POLICY (policy IDs like 'POL-FRD-02', 'POL-SLA-01')
   - ERROR_INCIDENT (error codes like 'ERR-429-BURST' and incident IDs like 'INC-2025-09')
   - CONFIG (config flags/parameters like 'ASYNC_FRAUD_MODE', 'CircuitBreakerConfig', 'SYNC_FRAUD_TIMEOUT_MS')
   - DATA_STORE (databases, caches, brokers like 'PostgresPrimary', 'IdempotencyStore', 'EventBusKafka')
   - DECISION_ADR (ADRs/RFCs like 'ADR-014', 'ADR-015')
2. Use exact canonical names from the document (preserve code identifiers like 'PaymentGateway', 'POST /v2/charges', 'POL-FRD-02').
3. Extract explicit directed relations between entities listed in `entities` using only the allowed RelationType enum.
   Pay special attention to CONFLICTS_WITH, REPLACES, CAUSED_BY, MITIGATED_BY, DEPENDS_ON, CALLS, ENFORCES, USES_CONFIG, AFFECTS.
4. Keep every summary and evidence concise (1-2 sentences max, strictly factual, zero speculation).
"""


class ExtractionCache:
    """Disk-backed cache keyed by source_file -> {file_hash, extraction}."""

    def __init__(self, cache_path: Path) -> None:
        self.cache_path = cache_path
        self._data: dict[str, Any] = self._load()

    def _load(self) -> dict[str, Any]:
        if not self.cache_path.exists():
            return {"kg_extractions": {}, "wiki_summaries": {}}
        try:
            loaded = json.loads(self.cache_path.read_text(encoding="utf-8"))
            loaded.setdefault("kg_extractions", {})
            loaded.setdefault("wiki_summaries", {})
            return loaded
        except Exception:  # noqa: BLE001
            return {"kg_extractions": {}, "wiki_summaries": {}}

    def save(self) -> None:
        self.cache_path.parent.mkdir(parents=True, exist_ok=True)
        self.cache_path.write_text(
            json.dumps(self._data, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )

    def get_extraction(self, source_file: str, file_hash: str) -> DocumentExtraction | None:
        entry = self._data["kg_extractions"].get(source_file)
        if entry and entry.get("file_hash") == file_hash:
            return DocumentExtraction.model_validate(entry["extraction"])
        return None

    def set_extraction(
        self, source_file: str, file_hash: str, extraction: DocumentExtraction
    ) -> None:
        self._data["kg_extractions"][source_file] = {
            "file_hash": file_hash,
            "extraction": extraction.model_dump(mode="json"),
        }

    def get_wiki_summary(self, node_id: str, summary_hash: str) -> str | None:
        entry = self._data["wiki_summaries"].get(node_id)
        if entry and entry.get("hash") == summary_hash:
            return str(entry["summary"])
        return None

    def set_wiki_summary(self, node_id: str, summary_hash: str, summary: str) -> None:
        self._data["wiki_summaries"][node_id] = {
            "hash": summary_hash,
            "summary": summary,
        }


class KnowledgeGraphExtractor:
    """Extracts entities and relations per document using Gemini Fast tier."""

    def __init__(self, llm: GeminiClient, cache: ExtractionCache | None = None) -> None:
        self.llm = llm
        self.cache = cache

    def extract_document(self, doc: LoadedDocument, force: bool = False) -> tuple[DocumentExtraction, bool]:
        """Return (DocumentExtraction, was_cached)."""
        if self.cache and not force:
            cached = self.cache.get_extraction(doc.source_file, doc.file_hash)
            if cached is not None:
                return cached, True

        prompt = (
            f"Document Path: {doc.source_file}\n"
            f"Category: {doc.category}\n"
            f"Title: {doc.title}\n\n"
            f"--- CONTENT ---\n{doc.text}\n--- END ---"
        )
        extraction = self.llm.generate_structured(
            prompt=prompt,
            schema=DocumentExtraction,
            system_instruction=EXTRACTION_SYSTEM_PROMPT,
            tier="fast",
            temperature=0.0,
        )

        if self.cache:
            self.cache.set_extraction(doc.source_file, doc.file_hash, extraction)
            self.cache.save()

        return extraction, False
