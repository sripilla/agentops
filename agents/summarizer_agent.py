"""Summarizer Agent: condenses the Research Agent's notes into a concise
summary, and extracts a list of discrete factual claims for the
Fact-Checker Agent to verify independently.
"""
import json
import re

from agents.base import call_agent
from state import PipelineState

SYSTEM_PROMPT = """You are a Summarizer Agent in a multi-agent fact-checking pipeline.
You receive research notes produced by a Research Agent and must:
1. Write a concise, well-organized summary (3-6 sentences) answering the original query.
2. Extract a list of 3-8 discrete, independently-checkable factual claims made in the
   summary (short, self-contained sentences — no pronouns referring outside the sentence).

Respond ONLY with valid JSON, no preamble, no markdown fences, in this exact shape:
{"summary": "...", "key_claims": ["claim 1", "claim 2", ...]}
"""


def _parse_json_response(text: str) -> dict:
    cleaned = re.sub(r"^```(json)?|```$", "", text.strip(), flags=re.MULTILINE).strip()
    return json.loads(cleaned)


def run(state: PipelineState, trace_parent) -> PipelineState:
    run_id = state["run_id"]
    query = state["query"]
    notes = state.get("research_notes", "")

    user_message = f"Original query: {query}\n\nResearch notes:\n{notes}"

    raw = call_agent(
        trace_parent=trace_parent,
        run_id=run_id,
        agent_name="summarizer_agent",
        task_type="summarization",
        system_prompt=SYSTEM_PROMPT,
        user_message=user_message,
    )

    try:
        parsed = _parse_json_response(raw)
        state["summary"] = parsed.get("summary", "")
        state["key_claims"] = parsed.get("key_claims", [])
    except (json.JSONDecodeError, AttributeError) as e:
        state.setdefault("errors", []).append(f"summarizer_agent JSON parse failed: {e}")
        # Degrade gracefully: use raw text as the summary, no claims to check
        state["summary"] = raw
        state["key_claims"] = []

    return state
