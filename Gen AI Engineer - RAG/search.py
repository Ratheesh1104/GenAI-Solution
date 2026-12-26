"""Hybrid search: BM25 + embeddings, merged with reciprocal rank fusion. Run to build: python search.py"""
import bm25s
import faiss
import numpy as np

from data import DATA, chunk, load_docs

INDEX = DATA / "index.faiss"
MODEL = "sentence-transformers/all-MiniLM-L6-v2"  # small, free, runs on CPU
CANDIDATES = 100  # chunks taken from each retriever before merging


def default_embedder():
    from sentence_transformers import SentenceTransformer

    model = SentenceTransformer(MODEL)
    return lambda texts: model.encode(
        texts, batch_size=64, normalize_embeddings=True, show_progress_bar=len(texts) > 100
    ).astype(np.float32)


class SearchEngine:
    def __init__(self, docs, embed=None, index_path=None):
        self.docs = docs
        self.embed = embed or default_embedder()
        self.chunks, self.owner = [], []
        for number, doc in enumerate(docs):
            for piece in chunk(doc["text"]):
                self.chunks.append(piece)
                self.owner.append(number)

        self.bm25 = bm25s.BM25()
        self.bm25.index(bm25s.tokenize(self.chunks, stopwords="en", show_progress=False),
                        show_progress=False)

        self.vectors = faiss.read_index(str(index_path)) if index_path and index_path.exists() else None
        if self.vectors is None or self.vectors.ntotal != len(self.chunks):
            embeddings = self.embed(self.chunks)
            # shortcut: exact search, switch to IndexIVFFlat or HNSW past about a million chunks
            self.vectors = faiss.IndexFlatIP(embeddings.shape[1])
            self.vectors.add(embeddings)
            if index_path:
                faiss.write_index(self.vectors, str(index_path))

    def _bm25(self, query, k):
        tokens = bm25s.tokenize(query, stopwords="en", show_progress=False)
        ids, scores = self.bm25.retrieve(tokens, k=k, show_progress=False)
        return [int(i) for i, score in zip(ids[0], scores[0]) if score > 0]

    def _dense(self, query, k):
        _, ids = self.vectors.search(self.embed([query]), k)
        return [int(i) for i in ids[0]]

    def search(self, query, n=5, mode="hybrid"):
        """Return the top n documents, each with its best matching excerpt."""
        if not query.strip():
            return []
        k = min(CANDIDATES, len(self.chunks))
        retrievers = {"bm25": [self._bm25], "dense": [self._dense], "hybrid": [self._bm25, self._dense]}
        scores, excerpts = {}, {}
        for retrieve in retrievers[mode]:
            ranked = {}  # document -> its best chunk, in rank order
            for i in retrieve(query, k):
                ranked.setdefault(self.owner[i], i)
            for rank, (doc, i) in enumerate(ranked.items()):
                scores[doc] = scores.get(doc, 0) + 1 / (60 + rank)
                excerpts.setdefault(doc, self.chunks[i])
        best = sorted(scores, key=scores.get, reverse=True)[:n]
        return [{**self.docs[d], "score": scores[d], "excerpt": excerpts[d]} for d in best]


def load_engine():
    return SearchEngine(load_docs(), index_path=INDEX)


if __name__ == "__main__":
    INDEX.unlink(missing_ok=True)  # rebuild: the documents may have changed
    engine = load_engine()
    print(f"Indexed {len(engine.docs)} documents as {len(engine.chunks)} chunks")
