"""LangGraph pipeline: retrieve -> summarize. Run: python summarize.py "your query" --words 100"""
import argparse
import re
from typing import TypedDict

from langchain_core.output_parsers import StrOutputParser
from langgraph.graph import END, START, StateGraph

import prompts
from llm import get_llm

WORDS_PER_DOC = 400  # keeps 5 documents inside free-tier token limits


class State(TypedDict, total=False):
    query: str
    n: int
    words: int
    results: list[dict]
    summary: str


def summarize(llm, query, texts, words):
    numbered = "\n\n".join(
        f"[{i}] {' '.join(text.split()[:WORDS_PER_DOC])}" for i, text in enumerate(texts, 1)
    )
    reply = llm.invoke([
        ("system", prompts.SUMMARIZE.format(words=words)),
        ("human", f"Query: {query}\n\nArticles:\n{numbered}"),
    ])
    return StrOutputParser().invoke(reply).strip()


def strip_citations(text):
    return re.sub(r"\s*\[\d+\]", "", text)


def build_pipeline(engine, llm):
    def retrieve(state):
        return {"results": engine.search(state["query"], state["n"])}

    def write_summary(state):
        texts = [r["text"] for r in state["results"][:5]]
        return {"summary": summarize(llm, state["query"], texts, state["words"])}

    graph = StateGraph(State)
    graph.add_node("retrieve", retrieve)
    graph.add_node("summarize", write_summary)
    graph.add_edge(START, "retrieve")
    graph.add_conditional_edges("retrieve", lambda s: "summarize" if s["results"] else END)
    graph.add_edge("summarize", END)
    return graph.compile()


if __name__ == "__main__":
    from search import load_engine

    parser = argparse.ArgumentParser()
    parser.add_argument("query")
    parser.add_argument("--n", type=int, default=5)
    parser.add_argument("--words", type=int, default=100)
    args = parser.parse_args()
    out = build_pipeline(load_engine(), get_llm()).invoke(vars(args))
    for i, result in enumerate(out["results"], 1):
        print(f"[{i}] {result['excerpt'][:150]}...")
    print("\nSummary:", out.get("summary", "No matching documents."))
