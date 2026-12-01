"""Unified Rich CLI for RepoWiki-Graph: check-models, build, ask, export-viz, eval."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from src.config import get_settings
from src.llm import GeminiClient

console = Console()


def cmd_check_models(_args: argparse.Namespace) -> int:
    cfg = get_settings()
    llm = GeminiClient(cfg)
    console.print("[bold cyan]Querying Gemini API for active models on your API key...[/bold cyan]")
    models = llm.list_available_models()
    table = Table(title="Available Gemini Models")
    table.add_column("Model ID", style="green")
    table.add_column("Display Name")
    table.add_column("Supported Actions", style="dim")
    for m in models:
        table.add_row(m["id"], m["display_name"], ", ".join(m["actions"][:4]))
    console.print(table)
    console.print(
        f"\n[bold]Current .env configuration:[/bold]\n"
        f"  GEMINI_FAST_MODEL      = [yellow]{cfg.gemini_fast_model}[/yellow]\n"
        f"  GEMINI_REASONING_MODEL = [yellow]{cfg.gemini_reasoning_model}[/yellow]\n"
        f"  GEMINI_EMBEDDING_MODEL = [yellow]{cfg.gemini_embedding_model}[/yellow] ({cfg.gemini_embedding_dim}d)"
    )
    return 0


def cmd_build(args: argparse.Namespace) -> int:
    from src.graph.builder import load_graph
    from src.ingestion.pipeline import run_build_pipeline
    from src.viz.pyvis_export import export_pyvis_html

    cfg = get_settings()
    console.print("[bold cyan]Running RepoWiki-Graph build pipeline...[/bold cyan]")
    report = run_build_pipeline(
        settings=cfg,
        force_extract=args.force,
        skip_vector_store=args.skip_vector,
        use_llm_wiki_synthesis=not args.no_llm_wiki,
    )

    graph, _ = load_graph(cfg.kg_path)
    viz_path = export_pyvis_html(graph, cfg.graph_viz_path)

    table = Table(title="Build Summary")
    table.add_column("Stage", style="cyan")
    table.add_column("Details")
    table.add_row("Documents / Chunks", f"{report['documents']} docs -> {report['chunks']} chunks")
    if report["vector_store"]:
        vs = report["vector_store"]
        table.add_row(
            "ChromaDB Vector Store",
            f"embedded={vs['embedded_new_or_updated']}, cached={vs['skipped_cached']}, stale_removed={vs['deleted_stale']}",
        )
    kg = report["kg_extraction"]
    table.add_row(
        "Knowledge Graph",
        f"nodes={kg['nodes']}, edges={kg['edges']} (llm_calls={kg['extracted_via_llm']}, cached={kg['loaded_from_cache']})",
    )
    wiki = report["wiki"]
    table.add_row(
        "Auto-Wiki",
        f"pages={wiki['pages_generated']} (llm_synthesized={wiki['llm_synthesized_pages']}) -> {wiki['index_path']}",
    )
    table.add_row("PyVis HTML Graph", str(viz_path))
    tok = report["token_usage"]
    table.add_row(
        "Token Usage",
        f"total={tok['total_tokens']} (prompt={tok['prompt_tokens']}, output={tok['candidates_tokens']}, calls={tok['total_calls']})",
    )
    console.print(table)
    return 0


def cmd_ask(args: argparse.Namespace) -> int:
    from src.agent.graph import AgenticGraphWiki

    cfg = get_settings()
    agent = AgenticGraphWiki.from_settings(cfg)
    console.print(Panel(f"[bold]{args.question}[/bold]", title="Question", border_style="cyan"))

    res = agent.ask(args.question)

    # Print trace clearly
    for entry in res["trace_logs"]:
        node = entry["node"]
        step = entry["step"]
        if node == "router_planner":
            console.print(f"[bold magenta][Step {step}] Router ({entry['strategy']}):[/bold magenta] {entry['reasoning']}")
            for tc in entry.get("planned_tools", []):
                console.print(f"   -> [yellow]{tc['tool']}[/yellow]({tc['query']!r}) — {tc['rationale']}")
        elif node == "tool_executor":
            for ex in entry.get("executions", []):
                console.print(f"   [green]Tool Result:[/green] {ex}")
        elif node == "context_grader":
            console.print(f"[bold blue][Step {step}] Grader ({entry['verdict']}):[/bold blue] {entry['reasoning']}")

    if res["visited_nodes"]:
        console.print(f"\n[bold]Traversed Graph Nodes:[/bold] {', '.join(res['visited_nodes'])}")

    console.print(
        Panel(
            res["answer"],
            title=f"Answer (strategy={res['strategy']}, steps={res['steps']}, tokens={res['token_usage']['total_tokens']}, {res['latency_sec']}s)",
            border_style="green" if not res["abstained"] else "yellow",
        )
    )
    if res["citations"]:
        console.print("[dim]Citations: " + ", ".join(res["citations"]) + "[/dim]")
    return 0


def cmd_export_viz(args: argparse.Namespace) -> int:
    from src.graph.builder import load_graph
    from src.viz.pyvis_export import export_pyvis_html

    cfg = get_settings()
    graph, _ = load_graph(cfg.kg_path)
    out = Path(args.output) if args.output else cfg.graph_viz_path
    export_pyvis_html(graph, out)
    console.print(f"[green]Interactive PyVis graph exported to:[/green] {out}")
    return 0


def cmd_eval(args: argparse.Namespace) -> int:
    from evals.run_eval import run_benchmark

    cfg = get_settings()

    def _on_progress(idx: int, total: int, case) -> None:
        console.print(f"[cyan][{idx}/{total}][/cyan] ({case.category}) {case.id}: {case.question[:80]}...")

    res = run_benchmark(
        settings=cfg,
        limit=args.limit,
        category=args.category,
        progress_callback=_on_progress,
    )
    table = Table(title="Benchmark Results: Naive Vector RAG vs Agentic Graph-Wiki")
    table.add_column("Group", style="cyan")
    table.add_column("N", justify="center")
    table.add_column("Base Correct", justify="right")
    table.add_column("Agent Correct", justify="right", style="bold green")
    table.add_column("Base Non-Halluc", justify="right")
    table.add_column("Agent Non-Halluc", justify="right", style="bold green")
    table.add_column("Avg Tokens (B/A)", justify="right")

    for g in ("single_hop", "multi_hop", "out_of_scope", "overall"):
        if g not in res["summary"]:
            continue
        s = res["summary"][g]
        table.add_row(
            g,
            str(s["count"]),
            f"{s['baseline_correctness_pct']}%",
            f"{s['agent_correctness_pct']}%",
            f"{s['baseline_non_hallucination_pct']}%",
            f"{s['agent_non_hallucination_pct']}%",
            f"{s['baseline_avg_tokens']} / {s['agent_avg_tokens']}",
        )
    console.print(table)
    console.print(f"Markdown report saved to: [bold]{res['report_md']}[/bold]")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="repowiki-graph", description="RepoWiki-Graph CLI")
    sub = parser.add_subparsers(dest="command", required=True)

    p_check = sub.add_parser("check-models", help="List available Gemini models for your API key")
    p_check.set_defaults(func=cmd_check_models)

    p_build = sub.add_parser("build", help="Index docs into ChromaDB, build Knowledge Graph, and generate Auto-Wiki")
    p_build.add_argument("--force", action="store_true", help="Ignore KG extraction cache and re-extract all docs")
    p_build.add_argument("--skip-vector", action="store_true", help="Skip ChromaDB embedding step")
    p_build.add_argument("--no-llm-wiki", action="store_true", help="Generate Wiki pages using 0-token template only")
    p_build.set_defaults(func=cmd_build)

    p_ask = sub.add_parser("ask", help="Ask a question using LangGraph Agentic Retrieval")
    p_ask.add_argument("question", help="Natural language question (English or Vietnamese)")
    p_ask.set_defaults(func=cmd_ask)

    p_viz = sub.add_parser("export-viz", help="Export interactive PyVis HTML Knowledge Graph")
    p_viz.add_argument("--output", default=None, help="Output HTML file path")
    p_viz.set_defaults(func=cmd_export_viz)

    p_eval = sub.add_parser("eval", help="Run 25-question benchmark (Naive RAG vs Agentic Graph-Wiki)")
    p_eval.add_argument("--limit", type=int, default=None, help="Run only the first N questions")
    p_eval.add_argument(
        "--category",
        choices=["single_hop", "multi_hop", "out_of_scope"],
        default=None,
        help="Filter benchmark by question category",
    )
    p_eval.set_defaults(func=cmd_eval)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
