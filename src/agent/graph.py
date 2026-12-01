"""Compiled LangGraph StateGraph orchestrating RepoWiki-Graph's agentic retrieval."""

from __future__ import annotations

import time
from typing import Any

from langgraph.graph import END, START, StateGraph

from src.agent.nodes import AgentNodes
from src.agent.state import AgentState
from src.config import Settings, get_settings
from src.graph.builder import load_graph
from src.graph.query import GraphQueryEngine
from src.ingestion.vector_store import ChromaVectorStore
from src.llm import GeminiClient
from src.retrieval.tools import RetrievalToolkit


def _route_after_planner(state: AgentState) -> str:
    if state.get("pending_tool_calls"):
        return "tool_executor"
    return "synthesizer"


def _route_after_grader(state: AgentState) -> str:
    verdict = state.get("grader_verdict", "SUFFICIENT")
    step = state.get("step", 0)
    max_steps = state.get("max_steps", 4)
    if verdict == "NEED_MORE_INFO" and step < max_steps:
        return "router_planner"
    return "synthesizer"


class AgenticGraphWiki:
    """High-level facade wrapping the compiled LangGraph StateGraph."""

    def __init__(
        self,
        toolkit: RetrievalToolkit,
        llm: GeminiClient,
        max_steps: int = 4,
    ) -> None:
        self.toolkit = toolkit
        self.llm = llm
        self.max_steps = max_steps
        self.nodes = AgentNodes(toolkit=toolkit, llm=llm)
        self.app = self._compile()

    def _compile(self):
        workflow = StateGraph(AgentState)
        workflow.add_node("router_planner", self.nodes.router_planner)
        workflow.add_node("tool_executor", self.nodes.tool_executor)
        workflow.add_node("context_grader", self.nodes.context_grader)
        workflow.add_node("synthesizer", self.nodes.synthesizer)

        workflow.add_edge(START, "router_planner")
        workflow.add_conditional_edges(
            "router_planner",
            _route_after_planner,
            {
                "tool_executor": "tool_executor",
                "synthesizer": "synthesizer",
            },
        )
        workflow.add_edge("tool_executor", "context_grader")
        workflow.add_conditional_edges(
            "context_grader",
            _route_after_grader,
            {
                "router_planner": "router_planner",
                "synthesizer": "synthesizer",
            },
        )
        workflow.add_edge("synthesizer", END)
        return workflow.compile()

    def ask(self, question: str) -> dict[str, Any]:
        """Run multi-step agentic retrieval and return answer + reasoning trace + subgraph."""
        start = time.perf_counter()
        before_tokens = self.llm.tracker.snapshot()

        initial_state: AgentState = {
            "question": question,
            "step": 0,
            "max_steps": self.max_steps,
            "pending_tool_calls": [],
            "executed_signatures": [],
            "retrieved_chunks": [],
            "graph_findings": [],
            "wiki_pages_read": {},
            "visited_nodes": [],
            "visited_edges": [],
            "trace_logs": [],
        }

        final_state = self.app.invoke(initial_state)
        elapsed = round(time.perf_counter() - start, 2)
        usage = self.llm.tracker.delta_since(before_tokens)

        return {
            "question": question,
            "answer": final_state.get("final_answer", ""),
            "citations": final_state.get("citations", []),
            "abstained": final_state.get("abstained", False),
            "strategy": final_state.get("strategy", "HYBRID"),
            "steps": final_state.get("step", 0),
            "grader_verdict": final_state.get("grader_verdict", ""),
            "visited_nodes": final_state.get("visited_nodes", []),
            "visited_edges": final_state.get("visited_edges", []),
            "graph_findings": final_state.get("graph_findings", []),
            "wiki_pages_read": list((final_state.get("wiki_pages_read") or {}).keys()),
            "trace_logs": final_state.get("trace_logs", []),
            "token_usage": usage,
            "latency_sec": elapsed,
        }

    @classmethod
    def from_settings(
        cls,
        settings: Settings | None = None,
        llm: GeminiClient | None = None,
    ) -> "AgenticGraphWiki":
        cfg = settings or get_settings()
        client = llm or GeminiClient(cfg)
        graph, _ = load_graph(cfg.kg_path)
        graph_engine = GraphQueryEngine(graph)
        vector_store = ChromaVectorStore(cfg.chroma_dir, client)
        toolkit = RetrievalToolkit(
            vector_store=vector_store,
            graph_engine=graph_engine,
            wiki_pages_dir=cfg.wiki_pages_dir,
        )
        return cls(toolkit=toolkit, llm=client, max_steps=cfg.agent_max_steps)
