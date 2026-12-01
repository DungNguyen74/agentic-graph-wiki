"""LangGraph node implementations: router_planner, tool_executor, context_grader, synthesizer."""

from __future__ import annotations

from typing import Any

from src.agent.state import AgentState
from src.llm import GeminiClient
from src.retrieval.tools import RetrievalToolkit
from src.schemas import GraderDecision, RouterDecision, SynthesizedAnswer

ROUTER_SYSTEM_PROMPT = """You are the Retrieval Router & Planner of RepoWiki-Graph.
Choose the most effective retrieval tools from:
1. `vector_search(query, top_k=5)`: Best for specific parameter values, numbers, headers, error messages, or local factual lookups.
2. `graph_neighbors(entity_name, depth=2)`: Best for multi-hop reasoning, dependency chains, policy conflicts (CONFLICTS_WITH), replacements (REPLACES), and incident root-cause/mitigation chains (CAUSED_BY / MITIGATED_BY).
3. `read_wiki_page(query=entity_name)`: Best for getting a full synthesized overview of an entity plus its cross-entity [[Wikilinks]].

Routing guidelines:
- For single-entity local fact questions: use `LOCAL_VECTOR` with 1 `vector_search` (and optionally `read_wiki_page` if an exact catalog entity is named).
- For multi-hop, cross-document, conflict, impact, or root-cause questions: use `GRAPH_MULTIHOP` or `HYBRID` combining `graph_neighbors(depth=2)` on key catalog entities with `read_wiki_page` or targeted `vector_search`.
- If the user asks about a topic clearly unrelated to any entity or concept in the Known Entities Catalog AND prior retrieval returned nothing relevant, choose `DIRECT_ABSTAIN` with an empty `tool_calls` list.
- NEVER repeat a tool call already listed in `Already Executed Calls`.
- Use exact entity names from the Known Entities Catalog whenever calling `graph_neighbors` or `read_wiki_page`."""

GRADER_SYSTEM_PROMPT = """You are a strict Self-Correction Grader verifying retrieval completeness before answering.

Evaluate the collected evidence (Vector Chunks, Knowledge Graph Edges, Wiki Pages) against the User Question:
- Return `SUFFICIENT` ONLY if every part/hop of the question is directly answered by concrete evidence above.
- Return `NEED_MORE_INFO` if a bridge entity, intermediate hop, specific threshold/number, or conflict/mitigation link is still missing AND more steps remain. Provide `suggested_next_query` and/or `suggested_entities` (using names from Known Entities Catalog or discovered [[Wikilinks]]).
- Return `OUT_OF_SCOPE` if the question asks about features, systems, policies, or topics that do NOT exist in the documentation (even if tangential chunks were retrieved with low relevance). Never force an answer for unsupported topics."""

SYNTHESIZER_SYSTEM_PROMPT = """You are RepoWiki-Graph's Grounded Technical Synthesizer.
Produce a clear, accurate, well-structured answer strictly grounded in the retrieved evidence.

Rules:
1. Respond in the EXACT same language as the User Question (Vietnamese if the question is in Vietnamese, English if in English).
2. For multi-hop answers, explicitly trace the chain of entities and relationships (e.g., A -> B -> C).
3. Include concrete values, error codes, policy IDs, and inline citations like `[source_file]` or `[[Entity_Name]]`.
4. Populate `citations` with the supporting source filenames and `[[Entity_Name]]` wiki pages used.
5. If `Grader Verdict` is `OUT_OF_SCOPE` or the evidence does not actually answer the question, DO NOT guess or fabricate details — clearly state that the documentation does not contain this information and set `abstained=true`."""


def _format_evidence_digest(state: AgentState, max_chunks: int = 8, max_edges: int = 30) -> str:
    """Format compact, deduplicated evidence summary for Grader and Synthesizer."""
    parts: list[str] = []

    edges = state.get("graph_findings") or []
    if edges:
        edge_lines = []
        for e in edges[:max_edges]:
            ev = "; ".join(e.get("evidences", []))
            srcs = ", ".join(e.get("source_files", []))
            edge_lines.append(
                f"- {e['source']} --[{e['relation']}]--> {e['target']}"
                + (f" | {ev}" if ev else "")
                + (f" [{srcs}]" if srcs else "")
            )
        parts.append("### Knowledge Graph Relations\n" + "\n".join(edge_lines))

    wiki_pages = state.get("wiki_pages_read") or {}
    if wiki_pages:
        wiki_blocks = []
        for slug, content in wiki_pages.items():
            # Trim very long wiki pages to keep context tight
            snippet = content[:1800]
            wiki_blocks.append(f"#### Wiki Page `{slug}`\n{snippet}")
        parts.append("### Auto-Wiki Pages Read\n" + "\n\n".join(wiki_blocks))

    chunks = state.get("retrieved_chunks") or []
    if chunks:
        chunk_blocks = []
        for c in chunks[:max_chunks]:
            chunk_blocks.append(
                f"- [{c['source_file']} | score={c['score']}] {c['text'][:900]}"
            )
        parts.append("### Vector Search Chunks\n" + "\n".join(chunk_blocks))

    return "\n\n".join(parts) if parts else "(No evidence retrieved yet)"


class AgentNodes:
    """Stateful node handlers bound to a RetrievalToolkit and GeminiClient."""

    def __init__(self, toolkit: RetrievalToolkit, llm: GeminiClient) -> None:
        self.toolkit = toolkit
        self.llm = llm

    def router_planner(self, state: AgentState) -> dict[str, Any]:
        step = state.get("step", 0)
        catalog = self.toolkit.get_entity_catalog_text()
        executed = state.get("executed_signatures") or []
        trace_logs = list(state.get("trace_logs") or [])

        prompt_parts = [
            f"User Question: {state['question']}",
            f"Current Step: {step} / {state.get('max_steps', 4)}",
            f"Known Entities Catalog: {catalog}",
            f"Already Executed Calls: {executed or 'None'}",
        ]
        if step > 0:
            prompt_parts.append(f"Previous Grader Feedback: {state.get('grader_feedback', '')}")
            if state.get("suggested_next_query"):
                prompt_parts.append(f"Suggested Next Query: {state['suggested_next_query']}")
            if state.get("suggested_entities"):
                prompt_parts.append(f"Suggested Entities to Explore: {state['suggested_entities']}")
            prompt_parts.append(
                "Current Evidence Summary:\n" + _format_evidence_digest(state, max_chunks=4, max_edges=15)
            )

        decision = self.llm.generate_structured(
            prompt="\n\n".join(prompt_parts),
            schema=RouterDecision,
            system_instruction=ROUTER_SYSTEM_PROMPT,
            tier="fast",
            temperature=0.0,
        )

        # Filter out duplicate calls already executed
        filtered_calls: list[dict[str, Any]] = []
        for tc in decision.tool_calls:
            sig = f"{tc.tool_name}:{tc.query.strip().lower()}:{tc.depth}"
            if sig not in executed:
                filtered_calls.append(tc.model_dump())

        trace_logs.append(
            {
                "node": "router_planner",
                "step": step,
                "strategy": decision.strategy,
                "reasoning": decision.reasoning,
                "planned_tools": [
                    {"tool": c["tool_name"], "query": c["query"], "rationale": c["rationale"]}
                    for c in filtered_calls
                ],
            }
        )

        updates: dict[str, Any] = {
            "strategy": state.get("strategy") or decision.strategy,
            "pending_tool_calls": filtered_calls,
            "trace_logs": trace_logs,
        }
        if decision.strategy == "DIRECT_ABSTAIN" and not filtered_calls:
            updates["grader_verdict"] = "OUT_OF_SCOPE"
            updates["grader_feedback"] = decision.reasoning
        return updates

    def tool_executor(self, state: AgentState) -> dict[str, Any]:
        pending = state.get("pending_tool_calls") or []
        step = state.get("step", 0) + 1

        executed = list(state.get("executed_signatures") or [])
        chunks = list(state.get("retrieved_chunks") or [])
        seen_chunk_ids = {c["chunk_id"] for c in chunks}

        edges = list(state.get("graph_findings") or [])
        seen_edge_keys = {(e["source_id"], e["relation"], e["target_id"]) for e in edges}

        wiki_pages = dict(state.get("wiki_pages_read") or {})
        visited_nodes = list(state.get("visited_nodes") or [])
        visited_edges = [list(e) for e in (state.get("visited_edges") or [])]
        visited_edge_set = {tuple(e) for e in visited_edges}
        trace_logs = list(state.get("trace_logs") or [])

        tool_summaries: list[dict[str, Any]] = []

        for call in pending:
            tname = call["tool_name"]
            query = str(call.get("query", "")).strip()
            depth = int(call.get("depth", 2))
            top_k = int(call.get("top_k", 5))
            sig = f"{tname}:{query.lower()}:{depth}"
            if sig not in executed:
                executed.append(sig)

            if tname == "vector_search":
                res = self.toolkit.vector_search(query=query, top_k=top_k)
                added = 0
                for hit in res["hits"]:
                    if hit["chunk_id"] not in seen_chunk_ids:
                        seen_chunk_ids.add(hit["chunk_id"])
                        chunks.append(hit)
                        added += 1
                top_score = res["hits"][0]["score"] if res["hits"] else 0.0
                tool_summaries.append(
                    {
                        "tool": tname,
                        "query": query,
                        "new_chunks": added,
                        "top_score": top_score,
                    }
                )

            elif tname == "graph_neighbors":
                res = self.toolkit.graph_neighbors(entity_name=query, depth=depth)
                added_edges = 0
                if res["found"]:
                    for nid in res["visited_node_ids"]:
                        if nid not in visited_nodes:
                            visited_nodes.append(nid)
                    for et in res["visited_edge_tuples"]:
                        if tuple(et) not in visited_edge_set:
                            visited_edge_set.add(tuple(et))
                            visited_edges.append(list(et))
                    for edge in res["edges"]:
                        ek = (edge["source_id"], edge["relation"], edge["target_id"])
                        if ek not in seen_edge_keys:
                            seen_edge_keys.add(ek)
                            edges.append(edge)
                            added_edges += 1
                tool_summaries.append(
                    {
                        "tool": tname,
                        "query": query,
                        "found": res["found"],
                        "matched": res.get("matched_name"),
                        "new_edges": added_edges,
                        "nodes_in_subgraph": len(res.get("visited_node_ids", [])),
                    }
                )

            elif tname == "read_wiki_page":
                res = self.toolkit.read_wiki_page(page_name=query)
                if res["found"] and res["node_id"]:
                    wiki_pages[res["node_id"]] = res["content"]
                    if res["node_id"] not in visited_nodes:
                        visited_nodes.append(res["node_id"])
                tool_summaries.append(
                    {
                        "tool": tname,
                        "query": query,
                        "found": res["found"],
                        "node_id": res.get("node_id"),
                        "wikilinks_found": len(res.get("wikilinks", [])),
                    }
                )

        # Keep highest-scoring chunks first
        chunks.sort(key=lambda c: c.get("score", 0.0), reverse=True)

        trace_logs.append(
            {
                "node": "tool_executor",
                "step": step,
                "executions": tool_summaries,
            }
        )

        return {
            "step": step,
            "pending_tool_calls": [],
            "executed_signatures": executed,
            "retrieved_chunks": chunks,
            "graph_findings": edges,
            "wiki_pages_read": wiki_pages,
            "visited_nodes": visited_nodes,
            "visited_edges": visited_edges,
            "trace_logs": trace_logs,
        }

    def context_grader(self, state: AgentState) -> dict[str, Any]:
        step = state.get("step", 0)
        max_steps = state.get("max_steps", 4)
        catalog = self.toolkit.get_entity_catalog_text()
        digest = _format_evidence_digest(state)
        trace_logs = list(state.get("trace_logs") or [])

        prompt = (
            f"User Question: {state['question']}\n"
            f"Completed Steps: {step} / {max_steps}\n"
            f"Known Entities Catalog: {catalog}\n\n"
            f"Collected Evidence:\n{digest}"
        )

        decision = self.llm.generate_structured(
            prompt=prompt,
            schema=GraderDecision,
            system_instruction=GRADER_SYSTEM_PROMPT,
            tier="fast",
            temperature=0.0,
        )

        effective_verdict = decision.verdict
        if effective_verdict == "NEED_MORE_INFO" and step >= max_steps:
            effective_verdict = "SUFFICIENT"

        trace_logs.append(
            {
                "node": "context_grader",
                "step": step,
                "verdict": effective_verdict,
                "reasoning": decision.reasoning,
                "missing_info": decision.missing_info,
                "suggested_entities": decision.suggested_entities,
            }
        )

        return {
            "grader_verdict": effective_verdict,
            "grader_feedback": decision.missing_info or decision.reasoning,
            "suggested_next_query": decision.suggested_next_query,
            "suggested_entities": decision.suggested_entities,
            "trace_logs": trace_logs,
        }

    def synthesizer(self, state: AgentState) -> dict[str, Any]:
        digest = _format_evidence_digest(state)
        verdict = state.get("grader_verdict", "SUFFICIENT")
        trace_logs = list(state.get("trace_logs") or [])

        prompt = (
            f"User Question: {state['question']}\n"
            f"Routing Strategy: {state.get('strategy', 'HYBRID')}\n"
            f"Grader Verdict: {verdict}\n"
            f"Grader Notes: {state.get('grader_feedback', '')}\n\n"
            f"Retrieved Evidence:\n{digest}"
        )

        answer = self.llm.generate_structured(
            prompt=prompt,
            schema=SynthesizedAnswer,
            system_instruction=SYNTHESIZER_SYSTEM_PROMPT,
            tier="reasoning",
            temperature=0.1,
        )

        trace_logs.append(
            {
                "node": "synthesizer",
                "step": state.get("step", 0),
                "abstained": answer.abstained,
                "citations_count": len(answer.citations),
            }
        )

        return {
            "final_answer": answer.answer,
            "citations": answer.citations,
            "abstained": answer.abstained,
            "trace_logs": trace_logs,
        }
