# Report: Document Search and Summarization

## 1. Data and pre-processing
**Corpus:** CNN/DailyMail 3.0.0 (test split, 5,000 articles by default). It is large, public, and has human-written highlights that serve as reference summaries.

| Step | Reason |
|---|---|
| Collapse whitespace | Consistent text |
| Remove `(CNN)` prefixes, bylines and publishing stamps | They add noise to search |
| Drop articles under 50 words and exact duplicates | Nothing to search or summarize |
| Split into 180-word chunks, 30 overlapping | The embedding model reads only about 256 tokens |

## 2. Method
**Search:** BM25 matches exact words and names. `all-MiniLM-L6-v2` embeddings in FAISS match meaning. Reciprocal rank fusion merges the two rankings without needing comparable scores. A document is ranked by its best chunk, which is shown as the excerpt.

**Summarization:** a LangGraph pipeline sends the top 5 documents (first 400 words each) to the LLM with the query and the requested length, and asks for citations. The length is a target, not a hard limit.

**Efficiency and scaling:** embeddings are computed once and saved. FAISS search is exact now; an IVF or HNSW index would be used for millions of chunks. The BM25 index is rebuilt at start-up and should be saved to disk at larger sizes.

**Fine-tuning:** not done. Retrieval with a general model needs no training, and fine-tuning was left as future work.

## 3. Evaluation
- **Test set:** 50 random documents (fixed seed). The LLM writes one query for each, and that document counts as the correct result.
- **Search:** Hit@1, Hit@5 and MRR@10 for BM25, embeddings and hybrid.
- **Summaries:** ROUGE-1, ROUGE-2 and ROUGE-L against the dataset highlights, on 4 documents (15 planned, limited by Groq's daily request limit).
- **Human evaluation:** rate coherence, coverage and faithfulness from 1 to 5 in `eval/human_eval.csv`.

**Limits:** only one document counts as relevant, although others may also answer the query. Generated queries are probably easier than real ones.

### Results
LLM: `openai/gpt-oss-120b` on Groq.

#### Search (50 queries)
| Method | Hit@1 | Hit@5 | MRR@10 | ms/query |
|---|---|---|---|---|
| BM25 | 0.88 | 0.96 | 0.92 | 3 |
| Embeddings | 0.84 | 0.98 | 0.91 | 62 |
| Hybrid | 0.90 | 0.98 | 0.94 | 61 |

- Hybrid search had the best Hit@1 and MRR, and matched embeddings on Hit@5.
- BM25 did well, probably because the generated queries reuse names and places from the articles.
- BM25 was about 20 times faster. Most of the extra time is likely from embedding the query, and 61 ms is still fast enough for interactive use.
- With 50 queries, each one is worth 0.02, so these differences are small and need a larger test set to confirm.

#### Summaries (4 documents, preliminary)
| Metric | F1 |
|---|---|
| ROUGE-1 | 0.301 |
| ROUGE-2 | 0.069 |
| ROUGE-L | 0.208 |

- Word overlap with the highlights is low, especially for word pairs (ROUGE-2).
- A likely reason is that the model rephrases and focuses on the query, while the highlights are short editor-written points.
- ROUGE does not check whether facts are correct.

### Human ratings
4 summaries, scored 1 to 5. These scores were suggested by an AI assistant and have not yet been verified by a person.

| Summary | Coherence | Coverage | Faithfulness | Note |
|---|---|---|---|---|
| Jesus portrayals | 5 | 4 | 3 | Adds the year "2023", which is not in the article |
| Lincoln | 4 | 4 | 4 | One long sentence; presents the writer's argument as public observance |
| Jenson Button | 5 | 4 | 5 | Omits the concern about cooler weather |
| Mamadou Sakho | 5 | 5 | 5 | Accurate and complete |
| **Average** | **4.75** | **4.25** | **4.25** | |

## 4. Challenges and solutions
| Challenge | Solution |
|---|---|
| Articles are longer than the embedding model's input | Overlapping chunks |
| BM25 and embedding scores use different scales | Merge by rank |
| Groq's daily limit (100 requests) stopped the evaluation with error 429 | Cache queries and summaries so a rerun resumes |
| Some generated queries contain invented years, and one carried into a summary | Not fixed in these results; restrict the query prompt to facts in the article and rerun |
| Full articles made the rating sheet hard to read | Put the article in the last column, one line per cell |

## 5. Future work
Cross-encoder re-ranking, fine-tuned embeddings, human-written test queries, and hosting the interface.