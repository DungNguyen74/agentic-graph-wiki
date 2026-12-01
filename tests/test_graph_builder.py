"""Unit tests for KnowledgeGraphBuilder, entity resolution, serialization, and BFS traversal."""

from pathlib import Path

from src.graph.builder import KnowledgeGraphBuilder, load_graph, save_graph
from src.graph.query import GraphQueryEngine
from src.schemas import (
    DocumentExtraction,
    EntityType,
    ExtractedEntity,
    ExtractedRelation,
    RelationType,
)


def _sample_extractions() -> list[tuple[str, DocumentExtraction]]:
    ext1 = DocumentExtraction(
        entities=[
            ExtractedEntity(
                name="ADR-014",
                entity_type=EntityType.DECISION_ADR,
                summary="Proposes ASYNC_FRAUD_MODE for Enterprise merchants.",
                aliases=["Async Fraud Proposal"],
            ),
            ExtractedEntity(
                name="POL-FRD-02",
                entity_type=EntityType.POLICY,
                summary="Mandates sync fraud scoring for transactions over $500.",
            ),
            ExtractedEntity(
                name="POL-SLA-01",
                entity_type=EntityType.POLICY,
                summary="Requires P99 < 250ms on POST /v2/charges.",
            ),
        ],
        relations=[
            ExtractedRelation(
                source="ADR-014",
                relation=RelationType.CONFLICTS_WITH,
                target="POL-FRD-02",
                evidence="Bypassing synchronous scoring violates POL-FRD-02.",
            ),
            ExtractedRelation(
                source="POL-SLA-01",
                relation=RelationType.MITIGATED_BY,
                target="ADR-014",
                evidence="ADR-014 was proposed to meet POL-SLA-01 latency target.",
            ),
        ],
    )
    ext2 = DocumentExtraction(
        entities=[
            ExtractedEntity(
                name="Async Fraud Proposal",  # Alias of ADR-014 -> should merge!
                entity_type=EntityType.DECISION_ADR,
                summary="Blocked pending Risk Committee review.",
            ),
            ExtractedEntity(
                name="POST /v2/charges",
                entity_type=EntityType.API,
                summary="Synchronous payment charge endpoint.",
            ),
        ],
        relations=[
            ExtractedRelation(
                source="Async Fraud Proposal",
                relation=RelationType.AFFECTS,
                target="POST /v2/charges",
                evidence="Changes synchronous execution path of POST /v2/charges.",
            )
        ],
    )
    return [
        ("incidents/14_adr_014_async_fraud.md", ext1),
        ("apis/06_api_charge.md", ext2),
    ]


def test_graph_builder_alias_resolution_and_persistence(tmp_path: Path):
    builder = KnowledgeGraphBuilder()
    for src, ext in _sample_extractions():
        builder.add_extraction(src, ext)

    g = builder.build()
    # 4 unique entities because 'Async Fraud Proposal' merges into 'ADR-014'
    assert g.number_of_nodes() == 4
    assert g.number_of_edges() == 3

    adr_node = g.nodes["adr_014"]
    assert len(adr_node["summaries"]) == 2
    assert len(adr_node["source_files"]) == 2

    kg_file = tmp_path / "knowledge_graph.json"
    save_graph(g, kg_file, metadata={"test": True})
    loaded_g, meta = load_graph(kg_file)
    assert meta["node_count"] == 4
    assert loaded_g.number_of_edges() == 3

    engine = GraphQueryEngine(loaded_g)
    # Fuzzy/alias lookup
    res = engine.get_neighbors("POL-SLA-01", depth=2)
    assert res["found"] is True
    matched_names = {n["name"] for n in res["nodes"]}
    # 2-hop from POL-SLA-01 reaches ADR-014 (hop 1) and POL-FRD-02 & POST /v2/charges (hop 2)
    assert {"POL-SLA-01", "ADR-014", "POL-FRD-02", "POST /v2/charges"} <= matched_names

    path = engine.shortest_path("POL-SLA-01", "POL-FRD-02")
    assert path == ["POL-SLA-01", "ADR-014", "POL-FRD-02"]
