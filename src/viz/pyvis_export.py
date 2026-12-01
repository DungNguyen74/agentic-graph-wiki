"""Export NetworkX Knowledge Graph to interactive PyVis HTML with traversal highlighting."""

from __future__ import annotations

from pathlib import Path
from typing import Iterable

import networkx as nx

ENTITY_COLORS: dict[str, str] = {
    "MODULE": "#3B82F6",          # Blue
    "API": "#10B981",             # Emerald
    "POLICY": "#F59E0B",          # Amber
    "ERROR_INCIDENT": "#EF4444",  # Red
    "CONFIG": "#8B5CF6",          # Violet
    "DATA_STORE": "#06B6D4",      # Cyan
    "DECISION_ADR": "#F97316",    # Orange
}


def build_pyvis_html(
    graph: nx.MultiDiGraph,
    highlight_nodes: Iterable[str] | None = None,
    highlight_edges: Iterable[tuple[str, str, str] | list[str]] | None = None,
    only_highlighted: bool = False,
    height: str = "640px",
) -> str:
    """Render NetworkX MultiDiGraph into standalone interactive PyVis HTML string."""
    from pyvis.network import Network

    hl_nodes = set(highlight_nodes or [])
    hl_edges = {tuple(e) for e in (highlight_edges or [])}
    has_highlight = bool(hl_nodes)

    net = Network(
        height=height,
        width="100%",
        bgcolor="#0F172A",
        font_color="#E2E8F0",
        directed=True,
        notebook=False,
    )
    net.barnes_hut(
        gravity=-3200,
        central_gravity=0.35,
        spring_length=160,
        spring_strength=0.04,
        damping=0.12,
    )

    nodes_to_render = (
        [n for n in graph.nodes() if n in hl_nodes]
        if (only_highlighted and has_highlight)
        else list(graph.nodes())
    )
    node_set = set(nodes_to_render)

    for node_id in nodes_to_render:
        data = graph.nodes[node_id]
        name = data.get("name", node_id)
        etype = data.get("entity_type", "MODULE")
        base_color = ENTITY_COLORS.get(etype, "#64748B")
        summaries = " ".join(data.get("summaries", [])[:2])
        sources = ", ".join(data.get("source_files", []))
        degree = graph.degree(node_id)

        is_hl = node_id in hl_nodes
        if has_highlight and not is_hl:
            node_color = {"background": "#334155", "border": "#475569"}
            size = 14 + min(degree * 1.5, 12)
            font_size = 11
        elif is_hl:
            node_color = {"background": base_color, "border": "#FDE047"}
            size = 24 + min(degree * 2.2, 18)
            font_size = 15
        else:
            node_color = {"background": base_color, "border": "#E2E8F0"}
            size = 16 + min(degree * 2.0, 18)
            font_size = 13

        tooltip = f"{name} [{etype}]\n{summaries}\nSources: {sources}"
        net.add_node(
            node_id,
            label=name,
            title=tooltip,
            color=node_color,
            size=size,
            borderWidth=4 if is_hl else 1.5,
            font={"size": font_size, "color": "#F8FAFC" if (is_hl or not has_highlight) else "#94A3B8"},
        )

    for src, tgt, edata in graph.edges(data=True):
        if src not in node_set or tgt not in node_set:
            continue
        rel = edata.get("relation", "RELATED_TO")
        evidences = " | ".join(edata.get("evidences", []))
        is_hl_edge = (src, rel, tgt) in hl_edges

        if is_hl_edge:
            edge_color = "#FDE047"
            width = 3.2
        elif rel == "CONFLICTS_WITH":
            edge_color = "#F43F5E"
            width = 2.4 if not has_highlight else 1.0
        elif has_highlight:
            edge_color = "#334155"
            width = 0.8
        else:
            edge_color = "#64748B"
            width = 1.4

        net.add_edge(
            src,
            tgt,
            label=rel,
            title=f"{rel}: {evidences}" if evidences else rel,
            color=edge_color,
            width=width,
            arrows="to",
            font={"size": 10, "color": "#FDE047" if is_hl_edge else "#94A3B8", "align": "middle"},
        )

    return net.generate_html(notebook=False)


def export_pyvis_html(
    graph: nx.MultiDiGraph,
    output_path: Path,
    highlight_nodes: Iterable[str] | None = None,
    highlight_edges: Iterable[tuple[str, str, str] | list[str]] | None = None,
    only_highlighted: bool = False,
) -> Path:
    """Write interactive PyVis HTML visualization to disk."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    html = build_pyvis_html(
        graph=graph,
        highlight_nodes=highlight_nodes,
        highlight_edges=highlight_edges,
        only_highlighted=only_highlighted,
    )
    output_path.write_text(html, encoding="utf-8")
    return output_path
