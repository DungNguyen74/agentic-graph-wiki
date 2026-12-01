"""LangGraph AgentState definition."""

from __future__ import annotations

from typing import Any, TypedDict


class AgentState(TypedDict, total=False):
    question: str
    strategy: str
    step: int
    max_steps: int
    pending_tool_calls: list[dict[str, Any]]
    executed_signatures: list[str]
    retrieved_chunks: list[dict[str, Any]]
    graph_findings: list[dict[str, Any]]
    wiki_pages_read: dict[str, str]
    visited_nodes: list[str]
    visited_edges: list[list[str]]  # [[src_id, relation, tgt_id], ...]
    grader_verdict: str
    grader_feedback: str
    suggested_next_query: str
    suggested_entities: list[str]
    trace_logs: list[dict[str, Any]]
    final_answer: str
    citations: list[str]
    abstained: bool
