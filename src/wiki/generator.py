"""Generates interlinked Markdown wiki pages from the Knowledge Graph."""

from __future__ import annotations

import hashlib
from collections import defaultdict
from pathlib import Path
from typing import Any

import networkx as nx

from src.graph.extractor import ExtractionCache
from src.llm import GeminiClient

WIKI_SYNTHESIS_PROMPT = """You are writing a crisp technical wiki overview for a single entity in a software platform.
Merge the provided multi-document notes into 2-3 clear, factual sentences.
- Preserve exact entity names, numbers, error codes, and policies.
- Mention key cross-entity relationships naturally using [[Entity_Name]] notation when relevant.
- Do NOT invent any detail not present in the notes."""


def _summary_hash(summaries: list[str], rel_lines: list[str]) -> str:
    payload = "\n".join(summaries + rel_lines)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()[:16]


class AutoWikiGenerator:
    """Generates `generated_wiki/pages/<slug>.md` and `generated_wiki/INDEX.md`."""

    def __init__(
        self,
        wiki_dir: Path,
        llm: GeminiClient | None = None,
        cache: ExtractionCache | None = None,
        use_llm_synthesis: bool = True,
    ) -> None:
        self.wiki_dir = wiki_dir
        self.pages_dir = wiki_dir / "pages"
        self.llm = llm
        self.cache = cache
        self.use_llm_synthesis = use_llm_synthesis

    def _synthesize_overview(
        self,
        node_id: str,
        name: str,
        entity_type: str,
        summaries: list[str],
        rel_lines: list[str],
    ) -> str:
        if not summaries:
            return f"`{name}` ({entity_type}) referenced in the platform documentation."
        if len(summaries) == 1 or not self.use_llm_synthesis or self.llm is None:
            return " ".join(summaries)

        shash = _summary_hash(summaries, rel_lines)
        if self.cache:
            cached = self.cache.get_wiki_summary(node_id, shash)
            if cached:
                return cached

        prompt = (
            f"Entity: {name} ({entity_type})\n\n"
            f"Notes from source documents:\n- " + "\n- ".join(summaries) + "\n\n"
            f"Known relationships:\n" + ("\n".join(rel_lines[:10]) or "None")
        )
        synthesized = self.llm.generate_text(
            prompt=prompt,
            system_instruction=WIKI_SYNTHESIS_PROMPT,
            tier="fast",
            temperature=0.1,
        )
        if self.cache and synthesized:
            self.cache.set_wiki_summary(node_id, shash, synthesized)
            self.cache.save()
        return synthesized or " ".join(summaries)

    def generate(self, graph: nx.MultiDiGraph) -> dict[str, Any]:
        """Generate all entity wiki pages and the root INDEX.md."""
        self.wiki_dir.mkdir(parents=True, exist_ok=True)
        self.pages_dir.mkdir(parents=True, exist_ok=True)

        # Clean stale pages from previous builds
        expected_files = {f"{nid}.md" for nid in graph.nodes()}
        for old_file in self.pages_dir.glob("*.md"):
            if old_file.name not in expected_files:
                old_file.unlink()

        grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
        llm_synthesized_count = 0

        for node_id, data in sorted(
            graph.nodes(data=True), key=lambda item: item[1].get("name", item[0])
        ):
            name = data.get("name", node_id)
            entity_type = data.get("entity_type", "MODULE")
            aliases = data.get("aliases", [])
            summaries = data.get("summaries", [])
            source_files = sorted(data.get("source_files", []))

            outgoing_lines: list[str] = []
            for _, tgt, edata in graph.out_edges(node_id, data=True):
                tgt_name = graph.nodes[tgt].get("name", tgt)
                rel = edata.get("relation", "RELATED_TO")
                ev = "; ".join(edata.get("evidences", []))
                outgoing_lines.append(
                    f"- **{rel}** -> [[{tgt_name}]] ([page](./{tgt}.md))"
                    + (f": {ev}" if ev else "")
                )

            incoming_lines: list[str] = []
            for src, _, edata in graph.in_edges(node_id, data=True):
                src_name = graph.nodes[src].get("name", src)
                rel = edata.get("relation", "RELATED_TO")
                ev = "; ".join(edata.get("evidences", []))
                incoming_lines.append(
                    f"- [[{src_name}]] ([page](./{src}.md)) **{rel}** -> `{name}`"
                    + (f": {ev}" if ev else "")
                )

            used_llm = len(summaries) > 1 and self.use_llm_synthesis and self.llm is not None
            if used_llm:
                llm_synthesized_count += 1
            overview = self._synthesize_overview(
                node_id=node_id,
                name=name,
                entity_type=entity_type,
                summaries=summaries,
                rel_lines=outgoing_lines + incoming_lines,
            )

            aliases_yaml = ", ".join(f'"{a}"' for a in aliases)
            sources_yaml = ", ".join(f'"{s}"' for s in source_files)
            degree = graph.degree(node_id)

            lines = [
                "---",
                f'id: "{node_id}"',
                f'name: "{name}"',
                f'type: "{entity_type}"',
                f"aliases: [{aliases_yaml}]",
                f"sources: [{sources_yaml}]",
                f"degree: {degree}",
                "---",
                "",
                f"# {name}",
                "",
                f"> **Entity Type:** `{entity_type}` | **Connections:** {len(outgoing_lines)} outgoing, {len(incoming_lines)} incoming | **Back to:** [Wiki Index](../INDEX.md)",
                "",
                "## Overview",
                overview,
                "",
            ]

            if len(summaries) > 1:
                lines.append("## Document Notes")
                for note in summaries:
                    lines.append(f"- {note}")
                lines.append("")

            lines.append("## Knowledge Graph Relationships")
            lines.append("")
            lines.append("### Outgoing")
            lines.extend(outgoing_lines or ["- *(None)*"])
            lines.append("")
            lines.append("### Incoming")
            lines.extend(incoming_lines or ["- *(None)*"])
            lines.append("")
            lines.append("## Source Documents")
            lines.extend([f"- `{s}`" for s in source_files] or ["- *(None)*"])
            lines.append("")

            page_path = self.pages_dir / f"{node_id}.md"
            page_path.write_text("\n".join(lines), encoding="utf-8")

            grouped[entity_type].append(
                {
                    "id": node_id,
                    "name": name,
                    "degree": degree,
                    "sources_count": len(source_files),
                    "overview": overview.splitlines()[0][:140],
                }
            )

        self._write_index(grouped, graph.number_of_nodes(), graph.number_of_edges())
        return {
            "pages_generated": graph.number_of_nodes(),
            "llm_synthesized_pages": llm_synthesized_count,
            "index_path": str(self.wiki_dir / "INDEX.md"),
        }

    def _write_index(
        self,
        grouped: dict[str, list[dict[str, Any]]],
        node_count: int,
        edge_count: int,
    ) -> None:
        lines = [
            "# RepoWiki-Graph — Auto-Generated Knowledge Wiki",
            "",
            f"> Automatically extracted from source documentation: **{node_count} entities** and **{edge_count} typed relationships**.",
            "",
            "Browse entities by category below. Every page contains cross-entity `[[Wikilinks]]`, directed graph edges, and source provenance.",
            "",
        ]

        for etype in sorted(grouped.keys()):
            items = sorted(grouped[etype], key=lambda x: (-x["degree"], x["name"]))
            lines.append(f"## {etype} ({len(items)})")
            lines.append("")
            lines.append("| Entity | Connections | Sources | Summary |")
            lines.append("| :--- | :---: | :---: | :--- |")
            for item in items:
                summary_clean = item["overview"].replace("|", "\\|")
                lines.append(
                    f"| [[{item['name']}]] ([open](./pages/{item['id']}.md)) | {item['degree']} | {item['sources_count']} | {summary_clean} |"
                )
            lines.append("")

        (self.wiki_dir / "INDEX.md").write_text("\n".join(lines), encoding="utf-8")
