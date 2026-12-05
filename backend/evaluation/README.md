# Retrieval benchmark

From the repository root, install the backend dependencies in a virtual environment and run the CPU benchmark.

```sh
python -m pip install -r backend/requirements.txt
python -m backend.evaluation.run --k 3
```

The first run downloads two model snapshots. For offline runs, supply their local directories with `--embedder PATH --reranker PATH`. The command prints each query's ranked chunk IDs and the aggregate scores as JSON. It runs independently of the API, PDF uploads, and Ollama.

## Data and scoring

[retrieval_eval.json](retrieval_eval.json) contains 16 original passages from two fictional handbooks and 12 questions with manually assigned relevant passage IDs. The internship-credit question has two valid answers, one from each handbook. The other questions each have one. Several passages are deliberately similar to relevant answers but address a different situation.

The runner embeds the passages with unit normalization and builds one FAISS inner-product index per document. For each question it retrieves up to ten candidates per document once. The baseline orders that pool by embedding similarity. The cross-encoder scores the same question–passage pairs and orders them by its own score. Both stages use the retrieval helpers used by chat.

- **Recall@K** is the fraction of a question's labeled passages in its first K results, averaged equally across questions.
- **MRR** averages the reciprocal rank of the first labeled passage across the full candidate ranking. A question with no retrieved relevant passage contributes zero.

## Reference run

| Stage | Recall@3 | MRR |
| --- | ---: | ---: |
| FAISS embedding search | 1.000 | 0.917 |
| After cross-encoder reranking | 1.000 | 0.875 |

Both stages found every labeled passage within the top three. Reranking reduced MRR on this small synthetic fixture. All 16 passages fit in the candidate pool, so this fixture exercises ranking but cannot measure how often a large index omits relevant passages.

The reference run used CPU inference on Windows with Python 3.11.13, sentence-transformers 5.1.0, PyTorch 2.8.0, NumPy 1.26.4, and faiss-cpu 1.11.0.post1. The runner pins the embedding model (`sentence-transformers/all-MiniLM-L6-v2`, revision `1110a243`) and reranker (`cross-encoder/ms-marco-MiniLM-L-6-v2`, revision `233902d2`). To evaluate another labeled corpus, pass a JSON file with the same schema using `--dataset PATH`.
