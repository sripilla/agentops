"""Streamlit demo UI.

Run with: streamlit run app.py
"""
import streamlit as st

from config import validate_settings
from graph import run_pipeline

st.set_page_config(page_title="AgentOps", page_icon="🔎", layout="centered")
st.title("🔎 AgentOps")
st.caption("Research → Summarize → Fact-Check, with full tracing and cost tracking.")

problems = validate_settings()
if problems:
    for p in problems:
        st.warning(p)

query = st.text_input("Ask a research question", placeholder="What caused the 2008 financial crisis?")
run_clicked = st.button("Run pipeline", type="primary", disabled=not query)

if run_clicked and query:
    with st.spinner("Researching, summarizing, and fact-checking..."):
        result = run_pipeline(query)

    st.subheader("Summary")
    st.write(result.get("summary", "(none)"))

    st.subheader("Fact-check results")
    verdicts = result.get("verdicts", [])
    if not verdicts:
        st.info("No claims were verified.")
    else:
        icon = {"supported": "✅", "unsupported": "❌", "uncertain": "⚠️"}
        for v in verdicts:
            st.markdown(
                f"{icon.get(v.get('verdict'), '⚠️')} **{v.get('claim')}**\n\n"
                f"{v.get('explanation', '')}"
            )
            if v.get("sources"):
                st.caption("Sources: " + ", ".join(v["sources"]))

    st.subheader("Sources used by Research Agent")
    for s in result.get("sources", []):
        st.markdown(f"- [{s['title']}]({s['url']})")

    if result.get("errors"):
        st.subheader("Warnings")
        for e in result["errors"]:
            st.error(e)
