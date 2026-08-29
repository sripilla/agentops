"""Shared state passed between nodes in the LangGraph pipeline."""
from typing import TypedDict, Optional


class ClaimVerdict(TypedDict):
    claim: str
    verdict: str  # "supported" | "unsupported" | "uncertain"
    explanation: str
    sources: list[str]


class PipelineState(TypedDict, total=False):
    # Input
    run_id: str
    query: str

    # Research Agent output
    research_notes: str
    sources: list[dict]  # [{title, url, snippet}]

    # Summarizer Agent output
    summary: str
    key_claims: list[str]

    # Fact-Checker Agent output
    verdicts: list[ClaimVerdict]
    overall_confidence: str  # "high" | "medium" | "low"

    # Final
    final_output: str

    # Bookkeeping
    errors: list[str]
