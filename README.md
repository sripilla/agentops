# AgentOps

Observable, production-grade multi-agent pipeline for research, summarization,
and fact-checking — built with LangGraph, Claude, and Langfuse.

```
User Query
   │
   ▼
[LangGraph Orchestrator]
   │
   ├─► Research Agent ──► DuckDuckGo web search
   ├─► Summarizer Agent
   └─► Fact-Checker Agent ──► per-claim evidence search
   │
   ▼
Final Verified Output
   │
   ▼
[Langfuse traces] ──► [cost_log.jsonl] ──► [dashboard]
```

## Status

This is the **Phase 1–3** build from the project plan: core agents, LangGraph
orchestration, and Langfuse tracing/cost logging are done and tested. Not yet
built: the automated eval suite, CI/CD gate, cost dashboard UI, and
containerized deployment (Phases 4–7) — see Roadmap below.

## Setup

```bash
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # then fill in your keys
```

You need:
- `ANTHROPIC_API_KEY` — required, agents won't run without it.
- `LANGFUSE_PUBLIC_KEY` / `LANGFUSE_SECRET_KEY` — optional. Free account at
  https://cloud.langfuse.com. Without these, tracing silently no-ops so you
  can still run everything locally.

No key is needed for web search (DuckDuckGo).

## Run

CLI:
```bash
python main.py "What caused the 2008 financial crisis?"
```

Streamlit UI:
```bash
streamlit run app.py
```

## Tests

```bash
pytest tests/ -v
```
Current tests cover pure logic (output composition, cost math) and run
without any API keys. Agent-level tests that call Claude live are part of
the Phase 4 eval suite, not this test folder.

## Project layout

```
agents/            research_agent.py, summarizer_agent.py, fact_checker_agent.py, base.py (shared LLM-call+tracing helper)
tools/             web_search.py, source_verification.py
tracing/           langfuse_client.py, cost_tracker.py
state.py           shared LangGraph state schema (TypedDict)
graph.py           LangGraph wiring: research -> summarize -> fact_check -> compose
main.py            CLI entry point
app.py             Streamlit demo UI
tests/             pytest suite
eval/, dashboard/, .github/workflows/   scaffolded, not yet implemented (see Roadmap)
```

## How tracing + cost tracking work

Every agent call goes through `agents/base.py::call_agent`, which:
1. Opens a Langfuse span nested under the run's top-level trace.
2. Logs the LLM call as a Langfuse "generation" with token usage.
3. Writes a row to `dashboard/cost_log.jsonl` via `tracing/cost_tracker.py`,
   independent of Langfuse, so a local cost dashboard doesn't depend on a
   third-party service being reachable.

Each pipeline run gets one `run_id` (UUID) that ties together its Langfuse
trace and all its cost-log rows — this is what Phase 4's eval suite and
Phase 6's dashboard will group by.

## Roadmap (Phases 4–7, not yet built)

- **Phase 4 — Eval pipeline**: benchmark query set + expected outputs;
  LLM-as-judge or rule-based scoring for correctness, plus latency/cost
  thresholds, all keyed off `run_id`.
- **Phase 5 — CI/CD**: GitHub Actions workflow (stub in
  `.github/workflows/`) that runs the eval suite on every push touching
  `agents/` or prompts, and blocks merge on regression.
- **Phase 6 — Cost dashboard**: Streamlit/Grafana view over
  `dashboard/cost_log.jsonl`, segmented by agent and task type.
- **Phase 7 — Deployment**: Dockerfile + deploy to Render/Railway.

Say the word and I'll build the next phase.
