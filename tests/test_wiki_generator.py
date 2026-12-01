"""Unit tests for Auto-Wiki Markdown generation and [[Wikilinks]]."""

from pathlib import Path

from src.graph.builder import KnowledgeGraphBuilder
from src.schemas import (
    DocumentExtraction,
    EntityType,
    ExtractedEntity,
    ExtractedRelation,
    RelationType,
)
from src.wiki.generator import AutoWikiGenerator


def test_auto_wiki_generates_pages_and_index(tmp_path: Path):
    builder = KnowledgeGraphBuilder()
    builder.add_extraction(
        "architecture/03_ledger_v2_migration.md",
        DocumentExtraction(
            entities=[
                ExtractedEntity(
                    name="LedgerV2",
                    entity_type=EntityType.MODULE,
                    summary="Immutable double-entry ledger.",
                ),
                ExtractedEntity(
                    name="LegacyLedger",
                    entity_type=EntityType.MODULE,
                    summary="Deprecated ledger with lock contention.",
                ),
            ],
            relations=[
                ExtractedRelation(
                    source="LedgerV2",
                    relation=RelationType.REPLACES,
                    target="LegacyLedger",
                    evidence="LedgerV2 replaces LegacyLedger across API v2.",
                )
            ],
        ),
    )
    graph = builder.build()
    gen = AutoWikiGenerator(wiki_dir=tmp_path / "wiki", llm=None, use_llm_synthesis=False)
    stats = gen.generate(graph)

    assert stats["pages_generated"] == 2
    index_text = (tmp_path / "wiki" / "INDEX.md").read_text(encoding="utf-8")
    assert "[[LedgerV2]]" in index_text
    assert "[[LegacyLedger]]" in index_text

    ledger_page = (tmp_path / "wiki" / "pages" / "ledgerv2.md").read_text(encoding="utf-8")
    assert "**REPLACES** -> [[LegacyLedger]]" in ledger_page
    assert "architecture/03_ledger_v2_migration.md" in ledger_page
