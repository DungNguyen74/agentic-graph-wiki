"""Unit tests for Benchmark dataset integrity, report rendering, and PyVis export."""

from pathlib import Path

from evals.run_eval import load_benchmark_cases, render_markdown_report, summarize_records
from src.config import PROJECT_ROOT
from src.graph.builder import KnowledgeGraphBuilder
from src.schemas import (
    DocumentExtraction,
    EntityType,
    EvalResultRecord,
    ExtractedEntity,
    ExtractedRelation,
    JudgeScore,
    RelationType,
)
from src.viz.pyvis_export import export_pyvis_html


def test_benchmark_dataset_has_25_balanced_cases():
    cases = load_benchmark_cases(PROJECT_ROOT / "evals" / "benchmark_dataset.json")
    assert len(cases) == 25
    assert sum(1 for c in cases if c.category == "single_hop") == 8
    assert sum(1 for c in cases if c.category == "multi_hop") == 12
    assert sum(1 for c in cases if c.category == "out_of_scope") == 5
    assert all(c.should_abstain for c in cases if c.category == "out_of_scope")


def test_benchmark_summary_and_markdown_rendering():
    rec = EvalResultRecord(
        case_id="Q09",
        category="multi_hop",
        question="Test multi-hop?",
        baseline_answer="Partial.",
        baseline_score=JudgeScore(correctness=0.4, groundedness=0.8, hallucinated=False, explanation="Missed hop"),
        baseline_tokens=600,
        baseline_latency_sec=1.2,
        agent_answer="Full chain.",
        agent_score=JudgeScore(correctness=1.0, groundedness=1.0, hallucinated=False, explanation="Complete"),
        agent_tokens=1100,
        agent_latency_sec=2.5,
        agent_steps=2,
        agent_visited_nodes=["adr_014", "pol_frd_02"],
    )
    summary = summarize_records([rec])
    assert summary["multi_hop"]["baseline_correctness_pct"] == 40.0
    assert summary["multi_hop"]["agent_correctness_pct"] == 100.0
    md = render_markdown_report(summary, [rec])
    assert "Naive Vector RAG vs Agentic Graph-Wiki" in md
    assert "100.0%" in md


def test_pyvis_html_export_with_highlight(tmp_path: Path):
    builder = KnowledgeGraphBuilder()
    builder.add_extraction(
        "test.md",
        DocumentExtraction(
            entities=[
                ExtractedEntity(name="PaymentGateway", entity_type=EntityType.MODULE, summary="Ingress"),
                ExtractedEntity(name="FraudEngine", entity_type=EntityType.MODULE, summary="Risk"),
            ],
            relations=[
                ExtractedRelation(
                    source="PaymentGateway",
                    relation=RelationType.CALLS,
                    target="FraudEngine",
                    evidence="Calls synchronously.",
                )
            ],
        ),
    )
    out = export_pyvis_html(
        builder.build(),
        tmp_path / "graph.html",
        highlight_nodes=["paymentgateway", "fraudengine"],
        highlight_edges=[("paymentgateway", "CALLS", "fraudengine")],
    )
    html = out.read_text(encoding="utf-8")
    assert "PaymentGateway" in html
    assert "FraudEngine" in html
    assert "vis-network" in html or "vis.Network" in html
