"""Web interface. Run: streamlit run app.py"""
import json
from pathlib import Path

import streamlit as st

from llm import get_llm
from search import load_engine
from summarize import build_pipeline

PAGE_SIZE = 5
QUERIES = Path("eval/queries.json")


@st.cache_resource(show_spinner="Loading the index...")
def pipeline():
    return build_pipeline(load_engine(), get_llm())


@st.cache_data
def suggestions():
    saved = list(json.loads(QUERIES.read_text()).values()) if QUERIES.exists() else []
    return saved or ["climate change talks", "football transfer news", "police investigation in London"]


st.title("Document search and summarization")
with st.form("search"):
    query = st.selectbox("Query (pick a suggestion or type your own)", suggestions(),
                         index=None, accept_new_options=True)
    words = st.slider("Summary length (words)", 30, 300, 100, step=10)
    n = st.slider("Number of results", 5, 30, 10)
    submitted = st.form_submit_button("Search")

if submitted and query:
    try:
        with st.spinner("Searching and summarizing..."):
            st.session_state.out = pipeline().invoke({"query": query, "n": n, "words": words})
        st.session_state.page = 1
    except Exception as error:  # show API or setup problems instead of a traceback
        st.session_state.pop("out", None)
        st.error(f"Search failed: {error}")

if out := st.session_state.get("out"):
    if not out["results"]:
        st.info("No matching documents.")
    else:
        st.subheader("Summary of the top 5")
        st.write(out["summary"])
        st.subheader("Results")
        pages = (len(out["results"]) - 1) // PAGE_SIZE + 1
        page = st.number_input(f"Page (of {pages})", 1, pages, key="page")
        start = (page - 1) * PAGE_SIZE
        for i, result in enumerate(out["results"][start:start + PAGE_SIZE], start + 1):
            with st.expander(f"[{i}] {result['excerpt'][:90]}..."):
                st.text(result["text"])
