Corpus: 5000 documents. Test queries: 50. Summaries: 4.

## Search
| Method | Hit@1 | Hit@5 | MRR@10 | ms/query |
|---|---|---|---|---|
| bm25 | 0.88 | 0.96 | 0.92 | 3 |
| dense | 0.84 | 0.98 | 0.91 | 62 |
| hybrid | 0.90 | 0.98 | 0.94 | 61 |

## Summaries
| Metric | F1 |
|---|---|
| rouge1 | 0.301 |
| rouge2 | 0.069 |
| rougeL | 0.208 |
