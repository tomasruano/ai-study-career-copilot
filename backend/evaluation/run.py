"""Run the retrieval benchmark from the repository root."""

import argparse
import json
from collections import defaultdict
from pathlib import Path

from backend.retrieval import EMBEDDER, RERANKER, rerank, semantic_candidates
from backend.retrieval_evaluation import compare_rankings, evaluate_rankings

DATASET = Path(__file__).with_name("retrieval_eval.json")
# Freeze benchmark weights independently of the models loaded by the live application.
EMBEDDER_REV = "1110a243fdf4706b3f48f1d95db1a4f5529b4d41"
RERANKER_REV = "233902d25c440f23af6f7d6e94d2946bac0bee0a"


def benchmark(dataset, embedder, reranker, k):
    import faiss
    import numpy as np

    chunks = defaultdict(list)
    ids = set()
    for chunk in dataset["chunks"]:
        if chunk["id"] in ids:
            raise ValueError(f"Duplicate chunk ID: {chunk['id']}")
        ids.add(chunk["id"])
        chunks[chunk["doc_id"]].append(chunk)

    cases = dataset["cases"]
    if not cases or k < 1:
        raise ValueError("Provide at least one case and a positive k")
    for case in cases:
        labels = set(case["relevant_chunk_ids"])
        if not labels or not labels <= ids:
            raise ValueError(f"Missing or unknown relevance labels: {case['query']}")

    indexes = {}
    for doc_id, passages in chunks.items():
        vectors = embedder.encode(
            [p["text"] for p in passages], normalize_embeddings=True
        )
        vectors = np.asarray(vectors, dtype="float32")
        index = faiss.IndexFlatIP(vectors.shape[1])
        index.add(vectors)
        indexes[doc_id] = index

    rankings = []
    for case in cases:
        query = case["query"]
        candidates = semantic_candidates(query, chunks, indexes, chunks, embedder)
        semantic = sorted(candidates, key=lambda pair: pair[0], reverse=True)
        row = {**case, "baseline": [chunk["id"] for _, chunk in semantic]}
        if reranker is not None:
            row["reranked"] = [
                chunk["id"] for chunk in rerank(query, candidates, reranker)
            ]
        rankings.append(row)

    if reranker is None:
        return {"baseline": evaluate_rankings(rankings, lambda row: row["baseline"], k)}
    return compare_rankings(
        rankings, lambda row: row["baseline"], lambda row: row["reranked"], k
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset", type=Path, default=DATASET)
    parser.add_argument("--k", type=int, default=3)
    parser.add_argument(
        "--embedder", default=EMBEDDER, help="Model ID or local snapshot"
    )
    parser.add_argument(
        "--reranker", default=RERANKER, help="Model ID or local snapshot"
    )
    parser.add_argument(
        "--baseline-only", action="store_true", help="Run the embedding stage alone"
    )
    args = parser.parse_args()
    if args.k < 1:
        parser.error("--k must be positive")

    from sentence_transformers import CrossEncoder, SentenceTransformer

    dataset = json.loads(args.dataset.read_text(encoding="utf-8"))
    embedder = SentenceTransformer(
        args.embedder,
        device="cpu",
        revision=EMBEDDER_REV if args.embedder == EMBEDDER else None,
    )
    reranker = None
    if not args.baseline_only:
        reranker = CrossEncoder(
            args.reranker,
            device="cpu",
            revision=RERANKER_REV if args.reranker == RERANKER else None,
        )
    print(json.dumps(benchmark(dataset, embedder, reranker, args.k), indent=2))


if __name__ == "__main__":
    main()
