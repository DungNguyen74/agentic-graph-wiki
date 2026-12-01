"""The 3 Agentic Retrieval Tools: vector_search, graph_neighbors, and read_wiki_page."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

from src.graph.builder import canonicalize_id
from src.graph.query import GraphQueryEngine
from src.ingestion.vector_store import ChromaVectorStore

_WIKILINK_RE = re.compile(r"\[\[([^\]]+)\]\]")


class RetrievalToolkit:
    """Unified tool interface combining ChromaDB, NetworkX Knowledge Graph, and Auto-Wiki."""

    def __init__(
        self,
        vector_store: ChromaVectorStore,
        graph_engine: GraphQueryEngine,
        wiki_pages_dir: Path,
    ) -> None:
        self.vector_store = vector_store
        self.graph_engine = graph_engine
        self.wiki_pages_dir = wiki_pages_dir

    def vector_search(
        self,
        query: str,
        top_k: int = 5,
        category: str | None = None,
    ) -> dict[str, Any]:
        """Semantic search for granular text chunks."""
        hits = self.vector_store.search(query=query, top_k=top_k, category=category)
        return {
            "tool": "vector_search",
            "query": query,
            "count": len(hits),
            "hits": hits,
        }

    def graph_neighbors(
        self,
        entity_name: str,
        depth: int = 2,
        relation_types: list[str] | None = None,
    ) -> dict[str, Any]:
        """Traverse direct and multi-hop neighbors of an entity on the Knowledge Graph."""
        result = self.graph_engine.get_neighbors(
            entity_name=entity_name,
            depth=max(1, min(depth, 3)),
            relation_types=relation_types,
        )
        return {
            "tool": "graph_neighbors",
            **result,
        }

    def read_wiki_page(self, page_name: str) -> dict[str, Any]:
        """Read a full auto-generated Wiki page by entity name, alias, or slug."""
        node_id, suggestions = self.graph_engine.resolve_entity(page_name)
        candidate_slug = node_id or canonicalize_id(page_name)
        page_path = self.wiki_pages_dir / f"{candidate_slug}.md"

        if not page_path.exists():
            # Fallback: try matching existing markdown filenames fuzzily
            available = [p.stem for p in self.wiki_pages_dir.glob("*.md")]
            return {
                "tool": "read_wiki_page",
                "found": False,
                "query": page_name,
                "suggestions": suggestions or available[:8],
                "content": "",
                "wikilinks": [],
                "node_id": None,
            }

        content = page_path.read_text(encoding="utf-8")
        wikilinks = list(dict.fromkeys(_WIKILINK_RE.findall(content)))
        return {
            "tool": "read_wiki_page",
            "found": True,
            "query": page_name,
            "node_id": candidate_slug,
            "page_path": page_path.name,
            "content": content,
            "wikilinks": wikilinks,
        }

    def get_entity_catalog_text(self) -> str:
        """Compact catalog of known KG entities for Router/Grader grounding."""
        catalog = self.graph_engine.get_entity_catalog()
        if not catalog:
            return "(empty graph)"
        return ", ".join(f"{e['name']} ({e['type']})" for e in catalog)
