"""
Single source of truth for all configuration.

Priority chain (highest → lowest):
  1. Real environment variables     ← Docker, k8s, CI/CD, production
  2. .env file on disk              ← local dev only, git-ignored
  3. Field defaults in this file    ← safe fallbacks

No vendor imports here.
Only primitive types + pydantic primitives.
"""
from __future__ import annotations

from functools import lru_cache
from typing import Literal

from pydantic import Field, SecretStr, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


# ─────────────────────────────────────────────
# Shared base: all sub-settings inherit this
# so every group auto-reads .env + env vars
# ─────────────────────────────────────────────

class _Base(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",              # local dev convenience
        env_file_encoding="utf-8",
        env_ignore_empty=True,        # treat empty string same as unset
        extra="ignore",               # unknown env vars don't crash
    )


# ─────────────────────────────────────────────
# Brain
# ─────────────────────────────────────────────

class BrainSettings(_Base):
    """
    Controls which LLM is used as the reasoning brain.

    Local dev (.env):
        BRAIN_MODEL=gemini-2.5-flash
        BRAIN_API_KEY=sk-xxx

    Docker / prod (environment: block or secrets manager):
        BRAIN_MODEL=gpt-4o
        BRAIN_API_KEY=<injected by secrets manager>
    """
    model_config = SettingsConfigDict(
        env_prefix="BRAIN_",
        env_file=".env",
        env_file_encoding="utf-8",
        env_ignore_empty=True,
        extra="ignore",
    )

    provider: Literal["litellm", "openai", "anthropic"] = "litellm"
    model:    str       = "gemini-2.5-flash"
    api_key:  SecretStr = Field(default=SecretStr(""))
    api_base: str       = ""          # empty = provider default endpoint

    # Fallback: tried automatically when primary raises BrainFailure
    fallback_model:    str | None = None
    fallback_api_key:  SecretStr  = Field(default=SecretStr(""))
    fallback_api_base: str        = ""

    # Generation defaults
    max_tokens:  int   = 1024
    temperature: float = 0.0

    @field_validator("model")
    @classmethod
    def model_not_empty(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("BRAIN_MODEL must not be empty")
        return v

    @field_validator("temperature")
    @classmethod
    def temperature_in_range(cls, v: float) -> float:
        if not 0.0 <= v <= 2.0:
            raise ValueError("BRAIN_TEMPERATURE must be between 0.0 and 2.0")
        return v


# ─────────────────────────────────────────────
# Hands (retrieval tools)
# ─────────────────────────────────────────────

class HandsSettings(_Base):
    """
    Controls which retrieval tools are active and in what order.
    Session tries hands left-to-right on failure.

    HANDS_ORDER=chroma,bm25         ← HW3 default
    HANDS_ORDER=pgvector,bm25       ← production swap, zero code change
    """
    model_config = SettingsConfigDict(
        env_prefix="HANDS_",
        env_file=".env",
        env_file_encoding="utf-8",
        env_ignore_empty=True,
        extra="ignore",
    )

    # Ordered list of active hands
    order: list[str] = Field(default=["chroma", "bm25"])

    # Shared embedding model (used by all hands that need one)
    embed_model: str = "paraphrase-multilingual-MiniLM-L12-v2"

    # ChromaDB (HW3 default — no server needed)
    chroma_persist_dir: str = "./docker/chromadb"
    chroma_collection:  str = "knowledge"

    # pgvector (production swap-in)
    pgvector_dsn: SecretStr = Field(default=SecretStr(""))

    # Reranker (cross-encoder post-processing)
    reranker_enabled: bool = True
    reranker_model:   str  = "cross-encoder/ms-marco-MiniLM-L-6-v2"

    @field_validator("order", mode="before")
    @classmethod
    def parse_order(cls, v: str | list[str]) -> list[str]:
        # Accept both comma string from env var and Python list
        if isinstance(v, str):
            return [h.strip() for h in v.split(",") if h.strip()]
        return v

    @field_validator("order")
    @classmethod
    def order_not_empty(cls, v: list[str]) -> list[str]:
        if not v:
            raise ValueError("HANDS_ORDER must contain at least one hand")
        return v


# ─────────────────────────────────────────────
# Session behaviour
# ─────────────────────────────────────────────

class SessionSettings(_Base):
    model_config = SettingsConfigDict(
        env_prefix="SESSION_",
        env_file=".env",
        env_file_encoding="utf-8",
        env_ignore_empty=True,
        extra="ignore",
    )

    max_hand_retries:  int   = 3
    max_brain_retries: int   = 1
    top_k_retrieve:    int   = 5
    top_k_first_stage: int   = 20
    critic_threshold:  int   = 3     # retry answer if critic score < this
    history_limit:     int   = 20    # max turns kept in memory


# ─────────────────────────────────────────────
# Observability
# ─────────────────────────────────────────────

class ObsSettings(_Base):
    """
    All observability is opt-in via env vars.
    Disabled by default so HW3 works without any tracing accounts.
    Enable individually in production as needed.
    """
    model_config = SettingsConfigDict(
        env_prefix="OBS_",
        env_file=".env",
        env_file_encoding="utf-8",
        env_ignore_empty=True,
        extra="ignore",
    )

    # LangSmith — trace every brain + hand call
    langsmith_enabled: bool      = False
    langsmith_api_key: SecretStr = Field(default=SecretStr(""))
    langsmith_project: str       = "hw3-rag"

    # Arize Phoenix — embedding drift + retrieval visualization
    phoenix_enabled: bool = False
    phoenix_host:    str  = "localhost"
    phoenix_port:    int  = 6006

    # RAGAs — faithfulness / recall scoring per query
    ragas_enabled:     bool  = True
    ragas_sample_rate: float = 1.0   # 0.0–1.0; 1.0 = score every query

    @field_validator("ragas_sample_rate")
    @classmethod
    def sample_rate_in_range(cls, v: float) -> float:
        if not 0.0 <= v <= 1.0:
            raise ValueError("OBS_RAGAS_SAMPLE_RATE must be 0.0–1.0")
        return v


# ─────────────────────────────────────────────
# Ingestion
# ─────────────────────────────────────────────

class IngestionSettings(_Base):
    model_config = SettingsConfigDict(
        env_prefix="INGEST_",
        env_file=".env",
        env_file_encoding="utf-8",
        env_ignore_empty=True,
        extra="ignore",
    )

    # Which source adapters are active (comma-separated)
    sources: list[str] = Field(default=["arxiv", "pdf", "markdown", "web"])

    # Chunking
    chunk_strategy: str = "recursive"   # "recursive" | "fixed"
    chunk_size:     int = 800
    chunk_overlap:  int = 100

    # PDF parsing mode
    pdf_hi_res: bool = False             # True = unstructured (slow, better for scans)

    # Web fetch timeout
    web_timeout: int = 15

    @field_validator("sources", mode="before")
    @classmethod
    def parse_sources(cls, v: str | list[str]) -> list[str]:
        if isinstance(v, str):
            return [s.strip() for s in v.split(",") if s.strip()]
        return v


# ─────────────────────────────────────────────
# Root Settings — composes all sub-groups
# ─────────────────────────────────────────────

class Settings(_Base):
    """
    Root settings object. Import and use via get_settings().

    Sub-groups are instantiated independently so each reads its own
    env prefix. Root-level cross-validation catches impossible combos.

    Promotion path:
      Local dev  → .env file, defaults mostly unchanged
      Docker     → environment: block in docker-compose.yml
      k8s / prod → inject env vars from secrets manager; .env absent
    """
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        env_ignore_empty=True,
        extra="ignore",
    )

    brain:     BrainSettings     = Field(default_factory=BrainSettings)
    hands:     HandsSettings     = Field(default_factory=HandsSettings)
    session:   SessionSettings   = Field(default_factory=SessionSettings)
    obs:       ObsSettings       = Field(default_factory=ObsSettings)
    ingestion: IngestionSettings = Field(default_factory=IngestionSettings)

    @model_validator(mode="after")
    def cross_validate(self) -> Settings:
        """
        Catch impossible combinations at startup.
        Fail loud with a clear message — never fail silently mid-request.
        """
        errors: list[str] = []

        # LangSmith enabled but no key
        if self.obs.langsmith_enabled:
            if not self.obs.langsmith_api_key.get_secret_value():
                errors.append(
                    "OBS_LANGSMITH_ENABLED=true but OBS_LANGSMITH_API_KEY is missing"
                )

        # pgvector in hand order but no DSN
        if "pgvector" in self.hands.order:
            if not self.hands.pgvector_dsn.get_secret_value():
                errors.append(
                    "'pgvector' is in HANDS_ORDER but HANDS_PGVECTOR_DSN is missing"
                )

        # litellm provider but no api_base (teacher proxy is required for HW3)
        if self.brain.provider == "litellm" and not self.brain.api_base:
            errors.append(
                "BRAIN_PROVIDER=litellm requires BRAIN_API_BASE "
                "(set to your LiteLLM proxy URL)"
            )

        if errors:
            bullet = "\n  • ".join(errors)
            raise ValueError(f"Configuration errors:\n  • {bullet}")

        return self

# ─────────────────────────────────────────────
# Singleton accessor
# ─────────────────────────────────────────────

@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """
    Returns the validated global Settings singleton.

    Validated exactly once on first call.
    Subsequent calls return the cached instance — zero overhead.

    For tests, use override_settings() or monkeypatch (see below).
    """
    return Settings()


def override_settings(custom: Settings) -> None:
    """
    Replace the singleton for the duration of a test.

    Usage in pytest:
        from core.config import override_settings, get_settings, Settings, BrainSettings

        def test_with_mock_brain():
            override_settings(Settings(brain=BrainSettings(model="mock")))
            try:
                result = my_function_that_calls_get_settings()
                assert ...
            finally:
                get_settings.cache_clear()   # restore for next test

    Or with pytest fixtures + monkeypatch (recommended):
        monkeypatch.setattr("core.config.get_settings", lambda: my_settings)
    """
    get_settings.cache_clear()
    # Re-wrap so lru_cache returns the custom instance
    get_settings.__wrapped__ = lambda: custom  # type: ignore[attr-defined]
    # Force the cache to populate with the override
    get_settings()