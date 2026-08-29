"""Research Agent: given a query, searches the web and synthesizes raw
findings + a source list for the Summarizer to work from.
"""
from tools.web_search import search
from agents.base import call_agent
from state import PipelineState
from config import settings

SYSTEM_PROMPT = """You are a Research Agent in a multi-agent fact-checking pipeline.
You are given a user query and a set of web search results (title, url, snippet).
Your job: synthesize the search results into clear, well-organized research notes.

Rules:
- Only use information present in the provided search results. Do not use outside knowledge.
- Attribute each notable finding to its source by URL.
- If the search results are thin, contradictory, or insufficient, say so explicitly.
- Output plain text research notes, not a final answer to the user — a Summarizer
  agent downstream will condense this into the final response.
"""


def run(state: PipelineState, trace_parent) -> PipelineState:
    query = state["query"]
    run_id = state["run_id"]

    results = search(query, max_results=settings.max_research_results)

    if not results:
        state["research_notes"] = "No search results were found for this query."
        state["sources"] = []
        return state

    formatted = "\n\n".join(
        f"[{i+1}] {r.title}\nURL: {r.url}\nSnippet: {r.snippet}"
        for i, r in enumerate(results)
    )
    user_message = f"Query: {query}\n\nSearch results:\n{formatted}"

    notes = call_agent(
        trace_parent=trace_parent,
        run_id=run_id,
        agent_name="research_agent",
        task_type="research",
        system_prompt=SYSTEM_PROMPT,
        user_message=user_message,
    )

    state["research_notes"] = notes
    state["sources"] = [r.to_dict() for r in results]
    return state
