"""Checks cleaning, search and the pipeline without internet or API keys. Run: python test_offline.py"""
import re
import zlib

import numpy as np
from langchain_core.language_models.fake_chat_models import FakeListChatModel

from data import chunk, clean
from search import SearchEngine
from summarize import build_pipeline, strip_citations


def fake_embed(texts):
    vectors = np.zeros((len(texts), 256), dtype=np.float32)
    for row, text in enumerate(texts):
        for word in re.findall(r"\w+", text.lower()):
            vectors[row, zlib.crc32(word.encode()) % 256] += 1
    return vectors / np.maximum(np.linalg.norm(vectors, axis=1, keepdims=True), 1e-9)


assert clean("(CNN) -- Rain fell.") == "Rain fell."
assert clean("By . Jane Doe . PUBLISHED: . 14:15 EST, 3 May 2013 . Rain fell.") == "Rain fell."
assert len(chunk("w " * 400)) == 3 and len(chunk("short text")) == 1

docs = [{"id": str(i), "text": text} for i, text in enumerate([
    "The football club signed a new striker on Tuesday.",
    "Heavy rain caused floods across the northern villages.",
    "Scientists launched a satellite to study the ocean.",
])]
engine = SearchEngine(docs, embed=fake_embed)
for mode in ("bm25", "dense", "hybrid"):
    assert engine.search("floods after heavy rain", 1, mode)[0]["id"] == "1", mode
assert engine.search("   ") == []

out = build_pipeline(engine, FakeListChatModel(responses=["Floods hit villages [1]."])).invoke(
    {"query": "floods", "n": 2, "words": 30})
assert strip_citations(out["summary"]) == "Floods hit villages."
print("All offline tests passed")
