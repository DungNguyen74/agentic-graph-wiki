"""Token-efficient Gemini API client wrapper using the official google-genai SDK."""

from __future__ import annotations

import re
import time
from dataclasses import dataclass, field
from typing import Any, Literal, TypeVar

from pydantic import BaseModel

from src.config import Settings, get_settings

T = TypeVar("T", bound=BaseModel)
ModelTier = Literal["fast", "reasoning"]


@dataclass
class TierUsage:
    calls: int = 0
    prompt_tokens: int = 0
    candidates_tokens: int = 0
    thoughts_tokens: int = 0
    total_tokens: int = 0


@dataclass
class TokenTracker:
    """Tracks token consumption across Gemini tiers for cost transparency."""

    by_tier: dict[str, TierUsage] = field(
        default_factory=lambda: {
            "fast": TierUsage(),
            "reasoning": TierUsage(),
            "embedding": TierUsage(),
        }
    )

    def record(
        self,
        tier: str,
        prompt_tokens: int = 0,
        candidates_tokens: int = 0,
        thoughts_tokens: int = 0,
        total_tokens: int = 0,
    ) -> None:
        usage = self.by_tier.setdefault(tier, TierUsage())
        usage.calls += 1
        usage.prompt_tokens += prompt_tokens
        usage.candidates_tokens += candidates_tokens
        usage.thoughts_tokens += thoughts_tokens
        usage.total_tokens += total_tokens or (prompt_tokens + candidates_tokens + thoughts_tokens)

    def snapshot(self) -> dict[str, Any]:
        total_prompt = sum(u.prompt_tokens for u in self.by_tier.values())
        total_output = sum(u.candidates_tokens for u in self.by_tier.values())
        total_thoughts = sum(u.thoughts_tokens for u in self.by_tier.values())
        total_all = sum(u.total_tokens for u in self.by_tier.values())
        total_calls = sum(u.calls for u in self.by_tier.values())
        return {
            "total_calls": total_calls,
            "prompt_tokens": total_prompt,
            "candidates_tokens": total_output,
            "thoughts_tokens": total_thoughts,
            "total_tokens": total_all,
            "by_tier": {
                k: {
                    "calls": v.calls,
                    "prompt_tokens": v.prompt_tokens,
                    "candidates_tokens": v.candidates_tokens,
                    "thoughts_tokens": v.thoughts_tokens,
                    "total_tokens": v.total_tokens,
                }
                for k, v in self.by_tier.items()
            },
        }

    def delta_since(self, before: dict[str, Any]) -> dict[str, Any]:
        after = self.snapshot()
        return {
            "calls": after["total_calls"] - before["total_calls"],
            "prompt_tokens": after["prompt_tokens"] - before["prompt_tokens"],
            "candidates_tokens": after["candidates_tokens"] - before["candidates_tokens"],
            "thoughts_tokens": after["thoughts_tokens"] - before["thoughts_tokens"],
            "total_tokens": after["total_tokens"] - before["total_tokens"],
        }


class GeminiClient:
    """Thin, reliable wrapper around google-genai with structured output & MRL embeddings."""

    def __init__(self, settings: Settings | None = None) -> None:
        self.settings = settings or get_settings()
        self.tracker = TokenTracker()
        self._client = None

    def _get_client(self):
        if self._client is None:
            if not self.settings.gemini_api_key:
                raise ValueError(
                    "GEMINI_API_KEY is missing. Copy .env.example to .env and set your API key."
                )
            from google import genai

            self._client = genai.Client(api_key=self.settings.gemini_api_key)
        return self._client

    def _model_for_tier(self, tier: ModelTier) -> str:
        return (
            self.settings.gemini_fast_model
            if tier == "fast"
            else self.settings.gemini_reasoning_model
        )

    def _thinking_budget_for_tier(self, tier: ModelTier) -> int:
        return (
            self.settings.thinking_budget_fast
            if tier == "fast"
            else self.settings.thinking_budget_reasoning
        )

    def _record_usage(self, tier: str, response: Any) -> None:
        meta = getattr(response, "usage_metadata", None)
        if not meta:
            self.tracker.record(tier)
            return
        self.tracker.record(
            tier=tier,
            prompt_tokens=int(getattr(meta, "prompt_token_count", 0) or 0),
            candidates_tokens=int(getattr(meta, "candidates_token_count", 0) or 0),
            thoughts_tokens=int(getattr(meta, "thoughts_token_count", 0) or 0),
            total_tokens=int(getattr(meta, "total_token_count", 0) or 0),
        )

    def _candidate_models_for_tier(self, tier: ModelTier) -> list[str]:
        """Return ordered primary + fallback models for resilience against 503 spikes."""
        primary = self._model_for_tier(tier)
        if tier == "fast":
            candidates = [primary, "gemini-3.5-flash-lite", "gemini-3.1-flash-lite"]
        else:
            candidates = [
                primary,
                "gemini-3.5-flash",
                self.settings.gemini_fast_model,
                "gemini-3.5-flash-lite",
            ]
        # Deduplicate preserving order
        seen: set[str] = set()
        ordered: list[str] = []
        for m in candidates:
            if m and m not in seen:
                seen.add(m)
                ordered.append(m)
        return ordered

    def _call_with_retry(self, fn, max_retries: int = 4):
        last_err = None
        for attempt in range(max_retries):
            try:
                return fn()
            except Exception as exc:  # noqa: BLE001
                last_err = exc
                msg = str(exc)
                lower = msg.lower()
                # Fast-fail on 503 UNAVAILABLE after 1 retry so fallback model can take over quickly
                if ("503" in lower or "unavailable" in lower) and attempt >= 1:
                    raise
                is_transient = any(
                    k in lower
                    for k in (
                        "429",
                        "rate",
                        "quota",
                        "resource_exhausted",
                        "503",
                        "500",
                        "timeout",
                        "disconnected",
                        "remoteprotocol",
                        "connection",
                        "reset",
                    )
                )
                if not is_transient or attempt == max_retries - 1:
                    raise
                # Respect Gemini's explicit retry delay if provided (e.g., "Please retry in 29.8s")
                match = re.search(r"retry\s+in\s+([0-9]+(?:\.[0-9]+)?)s", lower) or re.search(
                    r"retrydelay['\"]?:\s*['\"]?([0-9]+(?:\.[0-9]+)?)s", lower
                )
                delay = (float(match.group(1)) + 2.0) if match else (2.0 * (2**attempt))
                time.sleep(min(delay, 65.0))
        raise last_err  # pragma: no cover

    def _build_thinking_config(self, model: str, tier: ModelTier):
        """Return appropriate ThinkingConfig for Gemini 3+/4 (thinking_level) vs 2.5 (thinking_budget)."""
        from google.genai import types

        lower = model.lower()
        budget = self._thinking_budget_for_tier(tier)
        if "gemini-3" in lower or "gemini-4" in lower:
            level = "MINIMAL" if (tier == "fast" or budget <= 0) else "LOW"
            return types.ThinkingConfig(thinking_level=level)
        return types.ThinkingConfig(thinking_budget=budget)

    def _invoke_with_fallback(self, tier: ModelTier, build_fn):
        """Try primary model then fallback candidates on 503/404/quota errors."""
        last_err = None
        for model in self._candidate_models_for_tier(tier):
            try:
                return self._call_with_retry(lambda m=model: build_fn(m, include_thinking=True))
            except Exception as exc:  # noqa: BLE001
                err_lower = str(exc).lower()
                if "thinking" in err_lower or "invalid_argument" in err_lower:
                    try:
                        return self._call_with_retry(lambda m=model: build_fn(m, include_thinking=False))
                    except Exception as inner_exc:  # noqa: BLE001
                        last_err = inner_exc
                        inner_lower = str(inner_exc).lower()
                        if any(k in inner_lower for k in ("503", "unavailable", "404", "not_found")):
                            continue
                        raise
                last_err = exc
                if any(k in err_lower for k in ("503", "unavailable", "404", "not_found")):
                    continue
                raise
        raise last_err  # pragma: no cover

    def generate_structured(
        self,
        prompt: str,
        schema: type[T],
        system_instruction: str | None = None,
        tier: ModelTier = "fast",
        temperature: float = 0.1,
    ) -> T:
        """Generate a validated Pydantic object using Gemini Structured Outputs."""
        from google.genai import types

        client = self._get_client()

        def _invoke(model: str, include_thinking: bool):
            cfg_kwargs: dict[str, Any] = {
                "temperature": temperature,
                "response_mime_type": "application/json",
                "response_schema": schema,
            }
            if system_instruction:
                cfg_kwargs["system_instruction"] = system_instruction
            if include_thinking:
                cfg_kwargs["thinking_config"] = self._build_thinking_config(model, tier)
            config = types.GenerateContentConfig(**cfg_kwargs)
            return client.models.generate_content(
                model=model,
                contents=prompt,
                config=config,
            )

        response = self._invoke_with_fallback(tier, _invoke)
        self._record_usage(tier, response)
        parsed = getattr(response, "parsed", None)
        if isinstance(parsed, schema):
            return parsed
        raw_text = (getattr(response, "text", None) or "").strip()
        return schema.model_validate_json(raw_text)

    def generate_text(
        self,
        prompt: str,
        system_instruction: str | None = None,
        tier: ModelTier = "fast",
        temperature: float = 0.2,
    ) -> str:
        """Generate concise plain text."""
        from google.genai import types

        client = self._get_client()

        def _invoke(model: str, include_thinking: bool):
            cfg_kwargs: dict[str, Any] = {"temperature": temperature}
            if system_instruction:
                cfg_kwargs["system_instruction"] = system_instruction
            if include_thinking:
                cfg_kwargs["thinking_config"] = self._build_thinking_config(model, tier)
            return client.models.generate_content(
                model=model,
                contents=prompt,
                config=types.GenerateContentConfig(**cfg_kwargs),
            )

        response = self._invoke_with_fallback(tier, _invoke)
        self._record_usage(tier, response)
        return (getattr(response, "text", None) or "").strip()

    def embed_texts(
        self,
        texts: list[str],
        task_type: Literal["RETRIEVAL_DOCUMENT", "RETRIEVAL_QUERY"] = "RETRIEVAL_DOCUMENT",
        batch_size: int = 50,
    ) -> list[list[float]]:
        """Batch-embed texts using Gemini Embedding API with MRL dimensionality compression."""
        from google.genai import types

        if not texts:
            return []

        client = self._get_client()
        embeddings: list[list[float]] = []

        for start in range(0, len(texts), batch_size):
            batch = texts[start : start + batch_size]

            def _invoke(b=batch):
                return client.models.embed_content(
                    model=self.settings.gemini_embedding_model,
                    contents=b,
                    config=types.EmbedContentConfig(
                        task_type=task_type,
                        output_dimensionality=self.settings.gemini_embedding_dim,
                    ),
                )

            response = self._call_with_retry(_invoke)
            batch_embs = getattr(response, "embeddings", None) or []
            for emb in batch_embs:
                embeddings.append(list(emb.values))
            approx_tokens = sum(max(1, len(t) // 4) for t in batch)
            self.tracker.record("embedding", prompt_tokens=approx_tokens, total_tokens=approx_tokens)

        return embeddings

    def list_available_models(self) -> list[dict[str, Any]]:
        """Inspect active Gemini models available on the configured API key."""
        client = self._get_client()
        models: list[dict[str, Any]] = []
        for m in client.models.list():
            name = getattr(m, "name", "")
            short_name = name.removeprefix("models/")
            if "gemini" not in short_name.lower():
                continue
            actions = list(getattr(m, "supported_actions", None) or [])
            models.append(
                {
                    "id": short_name,
                    "display_name": getattr(m, "display_name", short_name),
                    "actions": actions,
                }
            )
        return sorted(models, key=lambda item: item["id"])
