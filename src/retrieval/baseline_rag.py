"""Baseline Naive Vector RAG for Day 3 quantitative benchmark comparison."""

from __future__ import annotations

import time
from typing import Any

from src.ingestion.vector_store import ChromaVectorStore
from src.llm import GeminiClient
from src.schemas import SynthesizedAnswer

BASELINE_SYSTEM_PROMPT = """You are a technical documentation assistant.
Answer the user's question using ONLY the retrieved text chunks below.
- Respond in the same language as the user's question.
- Cite source filenames (e.g. [policies/11_policy_fraud_scoring.md]).
- If the provided chunks do not contain the answer, clearly state that the documentation does not have this information and set abstained=true."""


class NaiveVectorRAG:
    """Single-shot top-k Vector RAG baseline (no graph traversal, no wiki, no self-correction)."""

    def __init__(
        self,
        vector_store: ChromaVectorStore,
        llm: GeminiClient,
        top_k: int = 5,
    ) -> None:
        self.vector_store = vector_store
        self.llm = llm
        self.top_k = top_k

    def ask(self, question: str) -> dict[str, Any]:
        start = time.perf_counter()
        before_tokens = self.llm.tracker.snapshot()

        hits = self.vector_store.search(query=question, top_k=self.top_k)
        context_blocks = [
            f"--- Chunk {i + 1} (source: {h['source_file']}, score: {h['score']}) ---\n{h['text']}"
            for i, h in enumerate(hits)
        ]
        context = "\n\n".join(context_blocks) or "(No chunks retrieved)"

        prompt = f"User Question: {question}\n\nRetrieved Chunks:\n{context}"
        result = self.llm.generate_structured(
            prompt=prompt,
            schema=SynthesizedAnswer,
            system_instruction=BASELINE_SYSTEM_PROMPT,
            tier="reasoning",
            temperature=0.1,
        )

        elapsed = round(time.perf_counter() - start, 2)
        usage = self.llm.tracker.delta_since(before_tokens)
        return {
            "answer": result.answer,
            "citations": result.citations,
            "abstained": result.abstained,
            "retrieved_chunks": hits,
            "token_usage": usage,
            "latency_sec": elapsed,
        }
