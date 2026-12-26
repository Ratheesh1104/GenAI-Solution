"""Evaluate search (Hit@k, MRR) and summaries (ROUGE). Run: python evaluate.py"""
import argparse
import csv
import json
import random
import time
from pathlib import Path

from langchain_core.output_parsers import StrOutputParser
from rouge_score import rouge_scorer

import prompts
from llm import get_llm
from search import load_engine
from summarize import strip_citations, summarize

OUT = Path("eval")
PAUSE = 5  # seconds between LLM calls, for free-tier rate limits


def make_queries(llm, docs):
    """One generated query per test document, cached so reruns cost nothing."""
    path = OUT / "queries.json"
    queries = json.loads(path.read_text()) if path.exists() else {}
    for doc in docs:
        if doc["id"] not in queries:
            reply = llm.invoke([("system", prompts.MAKE_QUERY), ("human", doc["text"][:2000])])
            queries[doc["id"]] = StrOutputParser().invoke(reply).strip().strip('"')
            path.write_text(json.dumps(queries, indent=2))
            time.sleep(PAUSE)
    return queries


def evaluate_search(engine, docs, queries):
    lines = ["| Method | Hit@1 | Hit@5 | MRR@10 | ms/query |", "|---|---|---|---|---|"]
    for mode in ("bm25", "dense", "hybrid"):
        ranks, start = [], time.perf_counter()
        for doc in docs:
            ids = [r["id"] for r in engine.search(queries[doc["id"]], 10, mode)]
            ranks.append(ids.index(doc["id"]) + 1 if doc["id"] in ids else 0)
        ms = (time.perf_counter() - start) * 1000 / len(docs)
        hit = lambda k: sum(0 < r <= k for r in ranks) / len(ranks)
        mrr = sum(1 / r for r in ranks if r) / len(ranks)
        lines.append(f"| {mode} | {hit(1):.2f} | {hit(5):.2f} | {mrr:.2f} | {ms:.0f} |")
    return "\n".join(lines)


def save_sheet(path, rows):
    # article goes last and each cell is one line, so the sheet stays readable
    columns = ["id", "summary", "reference",
               "coherence_1to5", "coverage_1to5", "faithfulness_1to5", "article"]
    with path.open("w", newline="", encoding="utf-8-sig") as file:
        sheet = csv.DictWriter(file, columns)
        sheet.writeheader()
        sheet.writerows({k: " ".join((v or "").split()) for k, v in row.items()} for row in rows.values())


def evaluate_summaries(llm, docs, queries):
    """Summaries already in the sheet are reused, so a rerun costs no requests and keeps your ratings."""
    path = OUT / "human_eval.csv"
    rows = {}
    if path.exists():
        with path.open(newline="", encoding="utf-8-sig") as file:
            rows = {row["id"]: row for row in csv.DictReader(file)}
    scorer = rouge_scorer.RougeScorer(["rouge1", "rouge2", "rougeL"], use_stemmer=True)
    totals = {"rouge1": 0, "rouge2": 0, "rougeL": 0}
    for doc in docs:
        if doc["id"] not in rows:
            summary = summarize(llm, queries[doc["id"]], [doc["text"]], 60)
            rows[doc["id"]] = {"id": doc["id"], "article": doc["text"],
                               "reference": doc["reference"], "summary": summary}
            time.sleep(PAUSE)
        save_sheet(path, rows)  # save at once: a rate limit can stop the next call
        summary = strip_citations(rows[doc["id"]]["summary"])
        for name, score in scorer.score(doc["reference"], summary).items():
            totals[name] += score.fmeasure / len(docs)
    return "\n".join(["| Metric | F1 |", "|---|---|"] + [f"| {k} | {v:.3f} |" for k, v in totals.items()])


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--queries", type=int, default=50, help="test documents for search")
    parser.add_argument("--summaries", type=int, default=15, help="of those, how many to summarize")
    args = parser.parse_args()

    OUT.mkdir(exist_ok=True)
    engine, llm = load_engine(), get_llm()
    test_docs = random.Random(42).sample(engine.docs, args.queries)
    queries = make_queries(llm, test_docs)

    report = (f"Corpus: {len(engine.docs)} documents. Test queries: {len(test_docs)}. "
              f"Summaries: {args.summaries}.\n\n## Search\n{evaluate_search(engine, test_docs, queries)}\n\n"
              f"## Summaries\n{evaluate_summaries(llm, test_docs[:args.summaries], queries)}\n")
    (OUT / "results.md").write_text(report)
    print(report)