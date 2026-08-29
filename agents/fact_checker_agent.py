"""Fact-Checker Agent: for each claim extracted by the Summarizer, gathers
fresh evidence via the source-verification tool and asks the LLM to judge
whether the evidence supports, contradicts, or is insufficient for the claim.
"""
import json
import re

from agents.base import call_agent
from tools.source_verification import gather_evidence_for_claims
from state import PipelineState

SYSTEM_PROMPT = """You are a Fact-Checker Agent in a multi-agent fact-checking pipeline.
You are given a list of claims, each paired with fresh web evidence (title, url, snippet)
gathered independently for that specific claim.

For each claim, decide:
- "supported": the evidence clearly backs the claim
- "unsupported": the evidence contradicts the claim
- "uncertain": the evidence is insufficient, mixed, or irrelevant to judge

Rules:
- Judge each claim only against the evidence provided for it, not general knowledge.
- Be conservative: prefer "uncertain" over guessing when evidence is thin.
- Cite the specific source URL(s) that informed each verdict.

Respond ONLY with valid JSON, no preamble, no markdown fences, in this exact shape:
{"verdicts": [{"claim": "...", "verdict": "supported|unsupported|uncertain",
"explanation": "...", "sources": ["url1", "url2"]}], "overall_confidence": "high|medium|low"}
"""


def _parse_json_response(text: str) -> dict:
    cleaned = re.sub(r"^```(json)?|```$", "", text.strip(), flags=re.MULTILINE).strip()
    return json.loads(cleaned)


def run(state: PipelineState, trace_parent) -> PipelineState:
    run_id = state["run_id"]
    claims = state.get("key_claims", [])

    if not claims:
        state["verdicts"] = []
        state["overall_confidence"] = "low"
        return state

    evidence_list = gather_evidence_for_claims(claims)
    formatted = "\n\n".join(
        f"Claim: {ev.claim}\nEvidence:\n"
        + "\n".join(
            f"  - [{r.title}]({r.url}): {r.snippet}" for r in ev.evidence
        ) if ev.evidence else f"Claim: {ev.claim}\nEvidence: (none found)"
        for ev in evidence_list
    )

    raw = call_agent(
        trace_parent=trace_parent,
        run_id=run_id,
        agent_name="fact_checker_agent",
        task_type="fact_checking",
        system_prompt=SYSTEM_PROMPT,
        user_message=formatted,
    )

    try:
        parsed = _parse_json_response(raw)
        state["verdicts"] = parsed.get("verdicts", [])
        state["overall_confidence"] = parsed.get("overall_confidence", "low")
    except (json.JSONDecodeError, AttributeError) as e:
        state.setdefault("errors", []).append(f"fact_checker_agent JSON parse failed: {e}")
        state["verdicts"] = []
        state["overall_confidence"] = "low"

    return state
