"""Centralized configuration loaded from environment variables (.env)."""

from functools import lru_cache
from pathlib import Path
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


PROJECT_ROOT = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    """Application settings with token-efficient Gemini defaults."""

    model_config = SettingsConfigDict(
        env_file=PROJECT_ROOT / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # Gemini API credentials & models
    gemini_api_key: str = Field(default="", alias="GEMINI_API_KEY")
    gemini_fast_model: str = Field(default="gemini-3.5-flash-lite", alias="GEMINI_FAST_MODEL")
    gemini_reasoning_model: str = Field(default="gemini-3.8-flash", alias="GEMINI_REASONING_MODEL")
    gemini_embedding_model: str = Field(default="gemini-embedding-001", alias="GEMINI_EMBEDDING_MODEL")
    gemini_embedding_dim: int = Field(default=768, alias="GEMINI_EMBEDDING_DIM")

    # Token budget controls
    thinking_budget_fast: int = Field(default=0, alias="THINKING_BUDGET_FAST")
    thinking_budget_reasoning: int = Field(default=512, alias="THINKING_BUDGET_REASONING")

    # Retrieval & agent guardrails
    agent_max_steps: int = Field(default=4, alias="AGENT_MAX_STEPS")
    vector_top_k: int = Field(default=5, alias="VECTOR_TOP_K")

    # Workspace paths
    data_dir: Path = Field(default=PROJECT_ROOT / "data_sample")
    wiki_dir: Path = Field(default=PROJECT_ROOT / "generated_wiki")
    storage_dir: Path = Field(default=PROJECT_ROOT / "storage")
    evals_dir: Path = Field(default=PROJECT_ROOT / "evals")

    @property
    def wiki_pages_dir(self) -> Path:
        return self.wiki_dir / "pages"

    @property
    def kg_path(self) -> Path:
        return self.wiki_dir / "knowledge_graph.json"

    @property
    def chroma_dir(self) -> Path:
        return self.storage_dir / "chroma_db"

    @property
    def cache_path(self) -> Path:
        return self.storage_dir / "index_cache.json"

    @property
    def graph_viz_path(self) -> Path:
        return self.storage_dir / "graph_viz.html"

    def ensure_dirs(self) -> None:
        """Create required output directories if they do not exist."""
        self.wiki_dir.mkdir(parents=True, exist_ok=True)
        self.wiki_pages_dir.mkdir(parents=True, exist_ok=True)
        self.storage_dir.mkdir(parents=True, exist_ok=True)
        self.chroma_dir.mkdir(parents=True, exist_ok=True)
        (self.evals_dir / "results").mkdir(parents=True, exist_ok=True)


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return cached settings instance."""
    return Settings()
