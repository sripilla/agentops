"""Central configuration loaded from environment variables."""
import os
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Settings:
    anthropic_api_key: str = os.getenv("ANTHROPIC_API_KEY", "")
    anthropic_model: str = os.getenv("ANTHROPIC_MODEL", "claude-sonnet-4-6")

    langfuse_public_key: str = os.getenv("LANGFUSE_PUBLIC_KEY", "")
    langfuse_secret_key: str = os.getenv("LANGFUSE_SECRET_KEY", "")
    langfuse_host: str = os.getenv("LANGFUSE_HOST", "https://cloud.langfuse.com")

    input_token_price_per_1m: float = float(os.getenv("INPUT_TOKEN_PRICE_PER_1M", "3.00"))
    output_token_price_per_1m: float = float(os.getenv("OUTPUT_TOKEN_PRICE_PER_1M", "15.00"))

    max_research_results: int = int(os.getenv("MAX_RESEARCH_RESULTS", "5"))
    agent_max_tokens: int = int(os.getenv("AGENT_MAX_TOKENS", "1500"))


settings = Settings()


def validate_settings() -> list[str]:
    """Return a list of human-readable problems with the current config, empty if OK."""
    problems = []
    if not settings.anthropic_api_key:
        problems.append("ANTHROPIC_API_KEY is not set (required to run agents).")
    if not settings.langfuse_public_key or not settings.langfuse_secret_key:
        problems.append(
            "LANGFUSE_PUBLIC_KEY / LANGFUSE_SECRET_KEY not set — tracing will be disabled."
        )
    return problems
