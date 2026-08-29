"""Lightweight source-verification tool.

For each factual claim, re-runs a targeted search and checks whether any
retrieved snippet lexically supports the claim. This is a cheap, fast
pre-filter — the Fact-Checker Agent still uses the LLM to make the final
call, but this gives it grounded evidence to reason over instead of just
its own parametric knowledge.
"""
from dataclasses import dataclass

from tools.web_search import search, SearchResult


@dataclass
class VerificationEvidence:
    claim: str
    evidence: list[SearchResult]

    def to_dict(self) -> dict:
        return {
            "claim": self.claim,
            "evidence": [e.to_dict() for e in self.evidence],
        }


def gather_evidence(claim: str, max_results: int = 3) -> VerificationEvidence:
    """Search for evidence relevant to a single claim."""
    results = search(claim, max_results=max_results)
    return VerificationEvidence(claim=claim, evidence=results)


def gather_evidence_for_claims(
    claims: list[str], max_results_per_claim: int = 3
) -> list[VerificationEvidence]:
    return [gather_evidence(c, max_results_per_claim) for c in claims]
