"""Download and clean CNN/DailyMail. Run: python data.py --docs 5000"""
import argparse
import json
import re
from pathlib import Path

DATA = Path("data")
DOCS = DATA / "docs.jsonl"


def clean(text):
    """Remove bylines and publishing stamps, which match queries but say nothing."""
    text = re.sub(r"\s+", " ", text).strip()
    text = re.sub(r"^By \. [^.]+ \. ", "", text)
    text = re.sub(r"(PUBLISHED|UPDATED): [.\s]*\d{1,2}:\d{2} [A-Z]{3}, [.\s]*\d{1,2} \w+ \d{4} [.\s|]*", "", text)
    text = re.sub(r"^\(CNN\)\s*(--\s*)?|^[A-Z][A-Za-z ,.]{0,40}\(CNN\)\s*(--\s*)?", "", text)
    return text.strip()


def chunk(text, size=180, overlap=30):
    """Overlapping word windows: the embedding model only reads about 256 tokens."""
    words = text.split()
    step = size - overlap
    return [" ".join(words[i:i + size]) for i in range(0, max(len(words) - overlap, 1), step)]


def prepare(limit, split):
    from datasets import load_dataset

    DATA.mkdir(exist_ok=True)
    rows = load_dataset("abisee/cnn_dailymail", "3.0.0", split=split)
    seen, count = set(), 0
    with DOCS.open("w", encoding="utf-8") as file:
        for row in rows:
            text = clean(row["article"])
            if len(text.split()) < 50 or text in seen:  # too short or duplicate
                continue
            seen.add(text)
            doc = {"id": row["id"], "text": text, "reference": row["highlights"]}
            file.write(json.dumps(doc) + "\n")
            count += 1
            if count == limit:
                break
    print(f"Saved {count} documents to {DOCS}")


def load_docs():
    with DOCS.open(encoding="utf-8") as file:
        return [json.loads(line) for line in file]


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--docs", type=int, default=5000)
    parser.add_argument("--split", default="test", help="use 'train' for more than 11,000 documents")
    args = parser.parse_args()
    prepare(args.docs, args.split)
