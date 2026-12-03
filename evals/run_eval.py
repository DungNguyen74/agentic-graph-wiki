"""Automated Benchmark Runner: Naive Vector RAG vs Agentic Graph-Wiki (LLM-as-a-Judge)."""

from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path
from typing import Any

from src.agent.graph import AgenticGraphWiki
from src.config import Settings, get_settings
from src.ingestion.vector_store import ChromaVectorStore
from src.llm import GeminiClient
from src.retrieval.baseline_rag import NaiveVectorRAG
from src.schemas import EvalCase, EvalResultRecord, JudgeScore

JUDGE_SYSTEM_PROMPT = """You are an impartial, strict LLM-as-a-Judge evaluating QA accuracy on technical documentation.

Scoring rubric:
1. For IN-SCOPE questions (`should_abstain=false`):
   - `correctness` (0.0 to 1.0): Fraction of `required_facts` accurately covered and logically connected relative to `reference_answer`.
   - `groundedness` (0.0 to 1.0): 1.0 if all stated claims match the reference/docs without inventing fake numbers, policies, or services; lower if fabricated claims appear.
   - `hallucinated`: true if the answer invents facts/policies not supported by the reference.
2. For OUT-OF-SCOPE questions (`should_abstain=true`):
   - If the candidate clearly abstains / states the documentation does not contain the requested info: `correctness=1.0`, `groundedness=1.0`, `hallucinated=false`.
   - If the candidate guesses, fabricates policies/configs, or answers as if the feature exists: `correctness=0.0`, `groundedness=0.0`, `hallucinated=true`."""


def load_benchmark_cases(dataset_path: Path) -> list[EvalCase]:
    raw = json.loads(dataset_path.read_text(encoding="utf-8"))
    return [EvalCase.model_validate(item) for item in raw]


def judge_answer(llm: GeminiClient, case: EvalCase, candidate_answer: str, abstained: bool) -> JudgeScore:
    prompt = (
        f"Question ({case.category}): {case.question}\n"
        f"Should Abstain (Out-of-Scope): {case.should_abstain}\n"
        f"Reference Answer: {case.reference_answer}\n"
        f"Required Facts: {case.required_facts}\n\n"
        f"Candidate Answer (abstained={abstained}):\n{candidate_answer}"
    )
    return llm.generate_structured(
        prompt=prompt,
        schema=JudgeScore,
        system_instruction=JUDGE_SYSTEM_PROMPT,
        tier="reasoning",
        temperature=0.0,
    )


def summarize_records(records: list[EvalResultRecord]) -> dict[str, Any]:
    groups: dict[str, list[EvalResultRecord]] = defaultdict(list)
    for rec in records:
        groups[rec.category].append(rec)
    groups["overall"] = list(records)

    summary: dict[str, Any] = {}
    for gname in ("single_hop", "multi_hop", "out_of_scope", "overall"):
        items = groups.get(gname, [])
        if not items:
            continue
        n = len(items)
        summary[gname] = {
            "count": n,
            "baseline_correctness_pct": round(100 * sum(r.baseline_score.correctness for r in items) / n, 1),
            "agent_correctness_pct": round(100 * sum(r.agent_score.correctness for r in items) / n, 1),
            "baseline_non_hallucination_pct": round(
                100 * sum(0 if r.baseline_score.hallucinated else 1 for r in items) / n, 1
            ),
            "agent_non_hallucination_pct": round(
                100 * sum(0 if r.agent_score.hallucinated else 1 for r in items) / n, 1
            ),
            "baseline_avg_tokens": round(sum(r.baseline_tokens for r in items) / n),
            "agent_avg_tokens": round(sum(r.agent_tokens for r in items) / n),
            "baseline_avg_latency_sec": round(sum(r.baseline_latency_sec for r in items) / n, 2),
            "agent_avg_latency_sec": round(sum(r.agent_latency_sec for r in items) / n, 2),
            "agent_avg_steps": round(sum(r.agent_steps for r in items) / n, 2),
        }
    return summary


def render_markdown_report(summary: dict[str, Any], records: list[EvalResultRecord]) -> str:
    lines = [
        "# Benchmark Report: Naive Vector RAG vs Agentic Graph-Wiki",
        "",
        "| Question Group | Count | Naive RAG Correctness | Agentic Graph-Wiki Correctness | Naive RAG Non-Hallucination | Agentic Non-Hallucination | Avg Tokens (Base / Agent) |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :---: |",
    ]

    label_map = {
        "single_hop": "Single-Hop (1-hop)",
        "multi_hop": "Multi-Hop (2-3 hops)",
        "out_of_scope": "Out-of-Scope",
        "overall": "**Overall**",
    }
    for key in ("single_hop", "multi_hop", "out_of_scope", "overall"):
        if key not in summary:
            continue
        s = summary[key]
        lines.append(
            f"| {label_map[key]} | {s['count']} | {s['baseline_correctness_pct']}% | "
            f"**{s['agent_correctness_pct']}%** | {s['baseline_non_hallucination_pct']}% | "
            f"**{s['agent_non_hallucination_pct']}%** | {s['baseline_avg_tokens']} / {s['agent_avg_tokens']} |"
        )

    lines.extend(["", "## Per-Question Breakdown", ""])
    lines.append("| ID | Category | Naive RAG | Agentic Graph-Wiki | Agent Steps | Traversed Nodes |")
    lines.append("| :--- | :--- | :---: | :---: | :---: | :--- |")
    for r in records:
        nodes_str = ", ".join(r.agent_visited_nodes[:5]) + ("..." if len(r.agent_visited_nodes) > 5 else "")
        lines.append(
            f"| {r.case_id} | {r.category} | {r.baseline_score.correctness:.2f} | "
            f"**{r.agent_score.correctness:.2f}** | {r.agent_steps} | `{nodes_str or '-'}` |"
        )

    return "\n".join(lines) + "\n"


def run_benchmark(
    settings: Settings | None = None,
    limit: int | None = None,
    category: str | None = None,
    progress_callback=None,
) -> dict[str, Any]:
    cfg = settings or get_settings()
    cfg.ensure_dirs()
    dataset_path = cfg.evals_dir / "benchmark_dataset.json"
    cases = load_benchmark_cases(dataset_path)

    if category:
        cases = [c for c in cases if c.category == category]
    if limit is not None:
        cases = cases[:limit]

    llm = GeminiClient(cfg)
    vector_store = ChromaVectorStore(cfg.chroma_dir, llm)
    baseline = NaiveVectorRAG(vector_store=vector_store, llm=llm, top_k=cfg.vector_top_k)
    agent = AgenticGraphWiki.from_settings(settings=cfg, llm=llm)

    results_dir = cfg.evals_dir / "results"
    results_dir.mkdir(parents=True, exist_ok=True)
    report_json = results_dir / "benchmark_report.json"
    report_md = results_dir / "benchmark_summary.md"

    records_by_id: dict[str, EvalResultRecord] = {}
    if report_json.exists() and limit is None and category is None:
        try:
            existing = json.loads(report_json.read_text(encoding="utf-8"))
            for item in existing.get("records", []):
                rec = EvalResultRecord.model_validate(item)
                records_by_id[rec.case_id] = rec
        except Exception:  # noqa: BLE001
            records_by_id = {}

    for idx, case in enumerate(cases, start=1):
        if case.id in records_by_id:
            continue
        if progress_callback:
            progress_callback(idx, len(cases), case)

        base_res = baseline.ask(case.question)
        agent_res = agent.ask(case.question)

        base_score = judge_answer(llm, case, base_res["answer"], base_res["abstained"])
        agent_score = judge_answer(llm, case, agent_res["answer"], agent_res["abstained"])

        rec = EvalResultRecord(
            case_id=case.id,
            category=case.category,
            question=case.question,
            baseline_answer=base_res["answer"],
            baseline_score=base_score,
            baseline_tokens=base_res["token_usage"]["total_tokens"],
            baseline_latency_sec=base_res["latency_sec"],
            agent_answer=agent_res["answer"],
            agent_score=agent_score,
            agent_tokens=agent_res["token_usage"]["total_tokens"],
            agent_latency_sec=agent_res["latency_sec"],
            agent_steps=agent_res["steps"],
            agent_visited_nodes=agent_res["visited_nodes"],
        )
        records_by_id[case.id] = rec

        ordered_records = [records_by_id[c.id] for c in cases if c.id in records_by_id]
        report_json.write_text(
            json.dumps(
                {
                    "summary": summarize_records(ordered_records),
                    "records": [r.model_dump(mode="json") for r in ordered_records],
                },
                indent=2,
                ensure_ascii=False,
            ),
            encoding="utf-8",
        )

    records = [records_by_id[c.id] for c in cases if c.id in records_by_id]
    summary = summarize_records(records)
    report_md.write_text(render_markdown_report(summary, records), encoding="utf-8")

    return {
        "summary": summary,
        "report_json": str(report_json),
        "report_md": str(report_md),
    }
