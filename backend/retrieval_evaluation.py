"""Reusable metrics for evaluating ranked RAG retrieval results."""

from collections.abc import Callable, Iterable


def recall_at_k(
    retrieved_ids: Iterable[str], relevant_ids: Iterable[str], k: int
) -> float:
    """Return the fraction of relevant chunks found in the first *k* results."""
    relevant = set(relevant_ids)
    if k < 1:
        raise ValueError("k must be positive")
    if not relevant:
        raise ValueError("relevant_ids must contain at least one chunk id")
    return len(set(list(retrieved_ids)[:k]) & relevant) / len(relevant)


def reciprocal_rank(retrieved_ids: Iterable[str], relevant_ids: Iterable[str]) -> float:
    """Return reciprocal rank of the first relevant result, or zero when absent."""
    relevant = set(relevant_ids)
    for position, chunk_id in enumerate(retrieved_ids, start=1):
        if chunk_id in relevant:
            return 1 / position
    return 0.0


def evaluate_rankings(
    cases: list[dict], retrieve: Callable[[dict], list[str]], k: int = 5
) -> dict:
    """Score a retriever against cases with query and relevant_chunk_ids fields."""
    if not cases:
        raise ValueError("at least one evaluation case is required")

    results = []
    for case in cases:
        retrieved_ids = retrieve(case)
        relevant_ids = case["relevant_chunk_ids"]
        results.append(
            {
                "query": case["query"],
                "retrieved_chunk_ids": retrieved_ids,
                "recallAtK": recall_at_k(retrieved_ids, relevant_ids, k),
                "reciprocalRank": reciprocal_rank(retrieved_ids, relevant_ids),
            }
        )

    return {
        "cases": len(results),
        "k": k,
        "recallAtK": sum(item["recallAtK"] for item in results) / len(results),
        "mrr": sum(item["reciprocalRank"] for item in results) / len(results),
        "results": results,
    }


def compare_rankings(
    cases: list[dict],
    baseline: Callable[[dict], list[str]],
    reranked: Callable[[dict], list[str]],
    k: int = 5,
) -> dict:
    """Evaluate baseline and reranked retrieval with the same cases and cutoff."""
    return {
        "baseline": evaluate_rankings(cases, baseline, k),
        "reranked": evaluate_rankings(cases, reranked, k),
    }
