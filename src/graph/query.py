"""Graph traversal, fuzzy entity resolution, and subgraph inspection."""

from __future__ import annotations

from collections import deque
from difflib import get_close_matches
from typing import Any

import networkx as nx

from src.graph.builder import _norm_key


class GraphQueryEngine:
    """Provides alias-aware entity lookup and multi-hop traversal over the Knowledge Graph."""

    def __init__(self, graph: nx.MultiDiGraph) -> None:
        self.graph = graph
        self._key_to_id: dict[str, str] = {}
        self._display_names: dict[str, str] = {}
        self._build_index()

    def _build_index(self) -> None:
        for node_id, data in self.graph.nodes(data=True):
            name = data.get("name", node_id)
            self._display_names[node_id] = name
            for label in [node_id, name, *(data.get("aliases") or [])]:
                nk = _norm_key(label)
                if nk:
                    self._key_to_id[nk] = node_id

    def resolve_entity(self, query: str) -> tuple[str | None, list[str]]:
        """Resolve an entity name or alias to a canonical node ID with fuzzy fallback."""
        nk = _norm_key(query)
        if not nk:
            return None, []

        if nk in self._key_to_id:
            return self._key_to_id[nk], []

        # Substring match (e.g. 'charges' -> 'POST /v2/charges')
        substring_hits: list[str] = []
        for k, nid in self._key_to_id.items():
            if nk in k or k in nk:
                if nid not in substring_hits:
                    substring_hits.append(nid)
        if len(substring_hits) == 1:
            return substring_hits[0], []
        if substring_hits:
            # Prefer shortest display name match
            substring_hits.sort(key=lambda nid: len(self._display_names[nid]))
            return substring_hits[0], [self._display_names[n] for n in substring_hits[1:5]]

        # Fuzzy close match on normalized keys
        close_keys = get_close_matches(nk, list(self._key_to_id.keys()), n=4, cutoff=0.6)
        if close_keys:
            best_id = self._key_to_id[close_keys[0]]
            suggestions = []
            for ck in close_keys[1:]:
                sname = self._display_names[self._key_to_id[ck]]
                if sname not in suggestions and self._key_to_id[ck] != best_id:
                    suggestions.append(sname)
            return best_id, suggestions

        return None, []

    def get_entity_catalog(self) -> list[dict[str, str]]:
        """Return compact catalog of all entities (used in Router/Grader prompts)."""
        catalog = []
        for node_id, data in sorted(
            self.graph.nodes(data=True), key=lambda item: item[1].get("name", item[0])
        ):
            catalog.append(
                {
                    "id": node_id,
                    "name": data.get("name", node_id),
                    "type": data.get("entity_type", "MODULE"),
                }
            )
        return catalog

    def get_neighbors(
        self,
        entity_name: str,
        depth: int = 2,
        relation_types: list[str] | None = None,
    ) -> dict[str, Any]:
        """BFS traversal up to `depth` hops across both outgoing and incoming edges."""
        node_id, suggestions = self.resolve_entity(entity_name)
        if node_id is None:
            return {
                "found": False,
                "query": entity_name,
                "suggestions": suggestions,
                "nodes": [],
                "edges": [],
                "visited_node_ids": [],
                "visited_edge_tuples": [],
            }

        rel_filter = {r.upper() for r in relation_types} if relation_types else None
        visited_depth: dict[str, int] = {node_id: 0}
        queue: deque[tuple[str, int]] = deque([(node_id, 0)])
        collected_edges: dict[tuple[str, str, str], dict[str, Any]] = {}

        while queue:
            curr, curr_d = queue.popleft()
            if curr_d >= depth:
                continue

            # Outgoing edges
            for _, target, edata in self.graph.out_edges(curr, data=True):
                rel = edata.get("relation", "RELATED_TO")
                if rel_filter and rel not in rel_filter:
                    continue
                key = (curr, rel, target)
                if key not in collected_edges:
                    collected_edges[key] = {
                        "source_id": curr,
                        "source": self._display_names.get(curr, curr),
                        "relation": rel,
                        "target_id": target,
                        "target": self._display_names.get(target, target),
                        "evidences": edata.get("evidences", []),
                        "source_files": edata.get("source_files", []),
                    }
                if target not in visited_depth:
                    visited_depth[target] = curr_d + 1
                    queue.append((target, curr_d + 1))

            # Incoming edges
            for source, _, edata in self.graph.in_edges(curr, data=True):
                rel = edata.get("relation", "RELATED_TO")
                if rel_filter and rel not in rel_filter:
                    continue
                key = (source, rel, curr)
                if key not in collected_edges:
                    collected_edges[key] = {
                        "source_id": source,
                        "source": self._display_names.get(source, source),
                        "relation": rel,
                        "target_id": curr,
                        "target": self._display_names.get(curr, curr),
                        "evidences": edata.get("evidences", []),
                        "source_files": edata.get("source_files", []),
                    }
                if source not in visited_depth:
                    visited_depth[source] = curr_d + 1
                    queue.append((source, curr_d + 1))

        nodes_info = []
        for nid, dist in sorted(visited_depth.items(), key=lambda x: (x[1], x[0])):
            ndata = self.graph.nodes[nid]
            nodes_info.append(
                {
                    "id": nid,
                    "name": ndata.get("name", nid),
                    "type": ndata.get("entity_type", "MODULE"),
                    "hop": dist,
                    "summary": " ".join(ndata.get("summaries", [])[:2]),
                    "source_files": ndata.get("source_files", []),
                }
            )

        return {
            "found": True,
            "query": entity_name,
            "matched_id": node_id,
            "matched_name": self._display_names[node_id],
            "suggestions": suggestions,
            "depth": depth,
            "nodes": nodes_info,
            "edges": list(collected_edges.values()),
            "visited_node_ids": list(visited_depth.keys()),
            "visited_edge_tuples": list(collected_edges.keys()),
        }

    def shortest_path(self, entity_a: str, entity_b: str) -> list[str]:
        """Return display-name shortest undirected path between two entities, if any."""
        id_a, _ = self.resolve_entity(entity_a)
        id_b, _ = self.resolve_entity(entity_b)
        if not id_a or not id_b:
            return []
        try:
            path = nx.shortest_path(self.graph.to_undirected(), id_a, id_b)
            return [self._display_names.get(n, n) for n in path]
        except nx.NetworkXNoPath:
            return []
