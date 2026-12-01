"""Offline unit tests for LangGraph Agentic Retrieval flow (mocked GeminiClient)."""

from pathlib import Path

from src.agent.graph import AgenticGraphWiki
from src.graph.builder import KnowledgeGraphBuilder
from src.graph.query import GraphQueryEngine
from src.llm import TokenTracker
from src.retrieval.tools import RetrievalToolkit
from src.schemas import (
    DocumentExtraction,
    EntityType,
    ExtractedEntity,
    ExtractedRelation,
    GraderDecision,
    RelationType,
    RouterDecision,
    SynthesizedAnswer,
    ToolCallRequest,
)
from src.wiki.generator import AutoWikiGenerator


class _MockVectorStore:
    def search(self, query: str, top_k: int = 5, category=None):
        if "bitcoin" in query.lower():
            return []
        return [
            {
                "chunk_id": "policies/11_policy_fraud_scoring.md::c000",
                "score": 0.91,
                "source_file": "policies/11_policy_fraud_scoring.md",
                "category": "policies",
                "heading_path": "POL-FRD-02",
                "text": "POL-FRD-02 requires synchronous FraudEngine scoring for transactions > $500.",
            }
        ]


class _ScriptedMockLLM:
    """Deterministic scripted LLM returning structured Pydantic decisions (0 API tokens)."""

    def __init__(self, mode: str = "multihop") -> None:
        self.mode = mode
        self.tracker = TokenTracker()
        self.router_calls = 0
        self.grader_calls = 0

    def generate_structured(self, prompt, schema, system_instruction=None, tier="fast", temperature=0.1):
        self.tracker.record(tier, prompt_tokens=100, candidates_tokens=50, total_tokens=150)

        if schema is RouterDecision:
            self.router_calls += 1
            if self.mode == "out_of_scope":
                return RouterDecision(
                    strategy="DIRECT_ABSTAIN",
                    reasoning="Bitcoin Lightning is absent from the entity catalog.",
                    tool_calls=[],
                )
            if self.router_calls == 1:
                return RouterDecision(
                    strategy="GRAPH_MULTIHOP",
                    reasoning="Traverse ADR-014 neighbors to discover conflict chain.",
                    tool_calls=[
                        ToolCallRequest(
                            tool_name="graph_neighbors",
                            query="ADR-014",
                            depth=2,
                            rationale="Find policies conflicting with ADR-014",
                        )
                    ],
                )
            return RouterDecision(
                strategy="HYBRID",
                reasoning="Read POL-FRD-02 wiki page and verify threshold via vector search.",
                tool_calls=[
                    ToolCallRequest(
                        tool_name="read_wiki_page",
                        query="POL-FRD-02",
                        rationale="Confirm full policy details",
                    ),
                    ToolCallRequest(
                        tool_name="vector_search",
                        query="POL-FRD-02 threshold $500",
                        rationale="Verify exact dollar threshold",
                    ),
                ],
            )

        if schema is GraderDecision:
            self.grader_calls += 1
            if self.grader_calls == 1:
                return GraderDecision(
                    verdict="NEED_MORE_INFO",
                    reasoning="Need exact dollar threshold from POL-FRD-02.",
                    missing_info="Dollar threshold for synchronous fraud check",
                    suggested_next_query="POL-FRD-02 threshold",
                    suggested_entities=["POL-FRD-02"],
                )
            return GraderDecision(
                verdict="SUFFICIENT",
                reasoning="All hops and numeric thresholds are verified.",
            )

        if schema is SynthesizedAnswer:
            if self.mode == "out_of_scope":
                return SynthesizedAnswer(
                    answer="The documentation does not contain information about Bitcoin Lightning payments.",
                    citations=[],
                    abstained=True,
                )
            return SynthesizedAnswer(
                answer="ADR-014 conflicts with POL-FRD-02 ($500 sync fraud threshold) while trying to meet POL-SLA-01.",
                citations=["incidents/14_adr_014_async_fraud.md", "[[POL-FRD-02]]"],
                abstained=False,
            )

        raise AssertionError(f"Unexpected schema: {schema}")


def _build_test_toolkit(tmp_path: Path) -> RetrievalToolkit:
    builder = KnowledgeGraphBuilder()
    builder.add_extraction(
        "incidents/14_adr_014_async_fraud.md",
        DocumentExtraction(
            entities=[
                ExtractedEntity(name="ADR-014", entity_type=EntityType.DECISION_ADR, summary="Async fraud proposal."),
                ExtractedEntity(name="POL-FRD-02", entity_type=EntityType.POLICY, summary="Sync fraud > $500."),
                ExtractedEntity(name="POL-SLA-01", entity_type=EntityType.POLICY, summary="P99 < 250ms."),
            ],
            relations=[
                ExtractedRelation(
                    source="ADR-014",
                    relation=RelationType.CONFLICTS_WITH,
                    target="POL-FRD-02",
                    evidence="Conflicts with > $500 synchronous scoring mandate.",
                ),
                ExtractedRelation(
                    source="POL-SLA-01",
                    relation=RelationType.MITIGATED_BY,
                    target="ADR-014",
                    evidence="ADR-014 aims to meet POL-SLA-01.",
                ),
            ],
        ),
    )
    graph = builder.build()
    wiki_dir = tmp_path / "wiki"
    AutoWikiGenerator(wiki_dir=wiki_dir, llm=None, use_llm_synthesis=False).generate(graph)

    return RetrievalToolkit(
        vector_store=_MockVectorStore(),  # type: ignore[arg-type]
        graph_engine=GraphQueryEngine(graph),
        wiki_pages_dir=wiki_dir / "pages",
    )


def test_agent_multihop_self_correction_loop(tmp_path: Path):
    toolkit = _build_test_toolkit(tmp_path)
    llm = _ScriptedMockLLM(mode="multihop")
    agent = AgenticGraphWiki(toolkit=toolkit, llm=llm, max_steps=4)  # type: ignore[arg-type]

    res = agent.ask("Why does ADR-014 conflict with fraud policy?")
    assert res["abstained"] is False
    assert res["steps"] == 2
    assert "adr_014" in res["visited_nodes"]
    assert "pol_frd_02" in res["visited_nodes"]
    assert "pol_frd_02" in res["wiki_pages_read"]
    assert res["token_usage"]["total_tokens"] > 0
    assert "POL-FRD-02" in res["answer"]


def test_agent_out_of_scope_abstains_cleanly(tmp_path: Path):
    toolkit = _build_test_toolkit(tmp_path)
    llm = _ScriptedMockLLM(mode="out_of_scope")
    agent = AgenticGraphWiki(toolkit=toolkit, llm=llm, max_steps=4)  # type: ignore[arg-type]

    res = agent.ask("Does NovaPay support Bitcoin Lightning?")
    assert res["abstained"] is True
    assert res["steps"] == 0
    assert res["strategy"] == "DIRECT_ABSTAIN"
