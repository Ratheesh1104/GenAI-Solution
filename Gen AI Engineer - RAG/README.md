# Document Search and Summarization

Hybrid search (BM25 + embeddings) over CNN/DailyMail news, with LLM summaries of the results.

## Setup
```
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env             # Windows: copy .env.example .env
```
Add your Groq key to `.env`. To switch provider, set `LLM_PROVIDER` to `anthropic`, `openai` or `gemini` and add that key.

## Run
```
python test_offline.py                               # no key or internet needed
python data.py --docs 5000                           # download and clean
python search.py                                     # build the index
python summarize.py "floods in England" --words 100  # command line
streamlit run app.py                                 # web interface
python evaluate.py                                   # writes eval/results.md
```
For a larger corpus: `python data.py --docs 50000 --split train`, then `python search.py`.

## Files
| File | Purpose |
|---|---|
| `data.py` | Download, clean, chunk |
| `search.py` | BM25 + FAISS with reciprocal rank fusion |
| `summarize.py` | LangGraph pipeline: retrieve, then summarize |
| `prompts.py` | All prompts |
| `llm.py` | Provider switch |
| `evaluate.py` | Hit@k, MRR, ROUGE, human rating sheet |
| `app.py` | Streamlit interface |
| `REPORT.md` | Project report |

## Results
| Search method | Hit@1 | Hit@5 | MRR@10 |
|---|---|---|---|
| BM25 | 0.88 | 0.96 | 0.92 |
| Embeddings | 0.84 | 0.98 | 0.91 |
| Hybrid | 0.90 | 0.98 | 0.94 |

Details, summary scores and limits are in `REPORT.md`.

## Notes
- Groq's free tier limits daily requests. If you see error 429, wait or set `LLM_MODEL` to another model. `evaluate.py` reuses saved queries and summaries.
- To run fewer summaries: `python evaluate.py --summaries 4`.