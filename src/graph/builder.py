"""Entity resolution, normalization, and NetworkX Knowledge Graph builder."""

from __future__ import annotations

import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import networkx as nx

from src.schemas import DocumentExtraction, EntityType

_NON_ALNUM_RE = re.compile(r"[^a-z0-9]+")


def canonicalize_id(name: str) -> str:
    """Normalize an entity name into a stable filesystem-safe slug ID."""
    cleaned = name.strip().lower().replace("/", "_")
    slug = _NON_ALNUM_RE.sub("_", cleaned).strip("_")
    return slug or "entity"


def _norm_key(name: str) -> str:
    """Aggressive lookup key ignoring spaces, hyphens, slashes, and casing."""
    return _NON_ALNUM_RE.sub("", name.strip().lower())


def _merge_unique(existing: list[str], additions: list[str]) -> list[str]:
    seen = {x.lower(): x for x in existing}
    result = list(existing)
    for item in additions:
        cleaned = item.strip()
        if cleaned and cleaned.lower() not in seen:
            seen[cleaned.lower()] = cleaned
            result.append(cleaned)
    return result


class KnowledgeGraphBuilder:
    """Merges per-document extractions into a unified, provenance-tracked NetworkX MultiDiGraph."""

    def __init__(self) -> None:
        self.graph: nx.MultiDiGraph = nx.MultiDiGraph()
        self._lookup_to_id: dict[str, str] = {}

    def _resolve_or_register_id(self, name: str, aliases: list[str] | None = None) -> str:
        candidates = [name, *(aliases or [])]
        for cand in candidates:
            key = _norm_key(cand)
            if key in self._lookup_to_id:
                node_id = self._lookup_to_id[key]
                for c in candidates:
                    ck = _norm_key(c)
                    if ck:
                        self._lookup_to_id[ck] = node_id
                return node_id

        node_id = canonicalize_id(name)
        for cand in candidates:
            ck = _norm_key(cand)
            if ck:
                self._lookup_to_id[ck] = node_id
        return node_id

    def add_extraction(self, source_file: str, extraction: DocumentExtraction) -> None:
        """Merge entities and relations from a single document into the graph."""
        local_name_map: dict[str, str] = {}

        for ent in extraction.entities:
            node_id = self._resolve_or_register_id(ent.name, ent.aliases)
            local_name_map[_norm_key(ent.name)] = node_id
            for alias in ent.aliases:
                local_name_map[_norm_key(alias)] = node_id

            if self.graph.has_node(node_id):
                node = self.graph.nodes[node_id]
                node["aliases"] = _merge_unique(
                    node["aliases"],
                    [a for a in [ent.name, *ent.aliases] if a.lower() != node["name"].lower()],
                )
                node["summaries"] = _merge_unique(node["summaries"], [ent.summary])
                node["source_files"] = _merge_unique(node["source_files"], [source_file])
            else:
                self.graph.add_node(
                    node_id,
                    id=node_id,
                    name=ent.name.strip(),
                    entity_type=ent.entity_type.value,
                    aliases=_merge_unique([], [a for a in ent.aliases if a.lower() != ent.name.lower()]),
                    summaries=[ent.summary.strip()] if ent.summary.strip() else [],
                    source_files=[source_file],
                )

        for rel in extraction.relations:
            src_id = local_name_map.get(_norm_key(rel.source)) or self._resolve_or_register_id(rel.source)
            tgt_id = local_name_map.get(_norm_key(rel.target)) or self._resolve_or_register_id(rel.target)
            if src_id == tgt_id:
                continue

            # Ensure endpoint nodes exist even if model referenced an entity only in relations
            for eid, raw_name in ((src_id, rel.source), (tgt_id, rel.target)):
                if not self.graph.has_node(eid):
                    self.graph.add_node(
                        eid,
                        id=eid,
                        name=raw_name.strip(),
                        entity_type=EntityType.MODULE.value,
                        aliases=[],
                        summaries=[],
                        source_files=[source_file],
                    )

            rel_type = rel.relation.value
            # Deduplicate edge by (src_id, tgt_id, rel_type)
            existing_edge_key = None
            if self.graph.has_edge(src_id, tgt_id):
                for k, data in self.graph[src_id][tgt_id].items():
                    if data.get("relation") == rel_type:
                        existing_edge_key = k
                        break

            if existing_edge_key is not None:
                edge_data = self.graph[src_id][tgt_id][existing_edge_key]
                edge_data["evidences"] = _merge_unique(edge_data["evidences"], [rel.evidence])
                edge_data["source_files"] = _merge_unique(edge_data["source_files"], [source_file])
            else:
                self.graph.add_edge(
                    src_id,
                    tgt_id,
                    relation=rel_type,
                    evidences=[rel.evidence.strip()] if rel.evidence.strip() else [],
                    source_files=[source_file],
                )

    def build(self) -> nx.MultiDiGraph:
        return self.graph


def save_graph(
    graph: nx.MultiDiGraph,
    output_path: Path,
    metadata: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Persist NetworkX MultiDiGraph to JSON with summary metadata."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    try:
        graph_data = nx.node_link_data(graph, edges="links")
    except TypeError:
        graph_data = nx.node_link_data(graph)

    payload = {
        "metadata": {
            "built_at_utc": datetime.now(timezone.utc).isoformat(),
            "node_count": graph.number_of_nodes(),
            "edge_count": graph.number_of_edges(),
            **(metadata or {}),
        },
        "graph": graph_data,
    }
    output_path.write_text(
        json.dumps(payload, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    return payload["metadata"]


def load_graph(kg_path: Path) -> tuple[nx.MultiDiGraph, dict[str, Any]]:
    """Load persisted NetworkX MultiDiGraph and metadata from knowledge_graph.json."""
    if not kg_path.exists():
        raise FileNotFoundError(
            f"Knowledge graph not found at {kg_path}. Run `python -m src.cli build` first."
        )
    payload = json.loads(kg_path.read_text(encoding="utf-8"))
    graph_data = payload.get("graph", payload)
    edge_key = "links" if "links" in graph_data else "edges"
    try:
        graph = nx.node_link_graph(graph_data, directed=True, multigraph=True, edges=edge_key)
    except TypeError:
        graph = nx.node_link_graph(graph_data, directed=True, multigraph=True)
    return graph, payload.get("metadata", {})
