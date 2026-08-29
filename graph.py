"""LangGraph pipeline: Research -> Summarize -> Fact-Check -> Compose.

Each node wraps an agent's `run(state, trace_parent)` function. The trace
parent (a Langfuse trace/span object, or a no-op if tracing is disabled) is
threaded through via a closure so agent modules don't need to know about
Langfuse at all.
"""
from __future__ import annotations
import uuid

from langgraph.graph import StateGraph, END

from state import PipelineState
from agents import research_agent, summarizer_agent, fact_checker_agent
from tracing import langfuse_client as lf


def _compose_final_output(state: PipelineState) -> PipelineState:
    summary = state.get("summary", "")
    verdicts = state.get("verdicts", [])

    lines = [summary, "", "---", "Fact-check results:"]
    if not verdicts:
        lines.append("No claims were verified (none extracted or fact-checking failed).")
    for v in verdicts:
        marker = {"supported": "✅", "unsupported": "❌", "uncertain": "⚠️"}.get(
            v.get("verdict", "uncertain"), "⚠️"
        )
        lines.append(f"{marker} {v.get('claim', '')} — {v.get('explanation', '')}")

    state["final_output"] = "\n".join(lines)
    return state


def build_graph(trace_parent):
    """Build a compiled LangGraph app. `trace_parent` is closed over by each
    node so every agent call in this run nests under the same trace."""

    graph = StateGraph(PipelineState)

    graph.add_node("research", lambda s: research_agent.run(s, trace_parent))
    graph.add_node("summarize", lambda s: summarizer_agent.run(s, trace_parent))
    graph.add_node("fact_check", lambda s: fact_checker_agent.run(s, trace_parent))
    graph.add_node("compose", _compose_final_output)

    graph.set_entry_point("research")
    graph.add_edge("research", "summarize")
    graph.add_edge("summarize", "fact_check")
    graph.add_edge("fact_check", "compose")
    graph.add_edge("compose", END)

    return graph.compile()


def run_pipeline(query: str) -> PipelineState:
    """Entry point: runs the full pipeline for one query, with a top-level
    Langfuse trace wrapping every agent call."""
    run_id = str(uuid.uuid4())

    with lf.trace_run(
        name="agentops_pipeline_run",
        input_data={"query": query},
        metadata={"run_id": run_id},
    ) as trace:
        app = build_graph(trace)
        initial_state: PipelineState = {"run_id": run_id, "query": query, "errors": []}
        final_state = app.invoke(initial_state)

    lf.flush()
    return final_state
