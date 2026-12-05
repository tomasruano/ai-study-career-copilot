from unittest.mock import Mock

import pytest

from backend.evaluation.run import benchmark
from backend.retrieval_evaluation import (
    compare_rankings,
    evaluate_rankings,
    recall_at_k,
    reciprocal_rank,
)


def test_recall_at_k_counts_all_known_relevant_chunks():
    assert recall_at_k(["a", "b", "c"], ["b", "c"], 2) == 0.5
    assert recall_at_k(["a", "b", "c"], ["b", "c"], 3) == 1.0


def test_recall_at_k_requires_a_relevant_label():
    with pytest.raises(ValueError, match="relevant_ids"):
        recall_at_k(["a"], [], 1)


def test_reciprocal_rank_rewards_earlier_relevant_results():
    assert reciprocal_rank(["wrong", "relevant"], ["relevant"]) == 0.5
    assert reciprocal_rank(["wrong"], ["relevant"]) == 0.0


def test_compare_rankings_reports_baseline_and_reranked_metrics():
    cases = [
        {"query": "q1", "relevant_chunk_ids": ["good"]},
        {"query": "q2", "relevant_chunk_ids": ["better"]},
    ]

    comparison = compare_rankings(
        cases,
        baseline=lambda case: ["wrong", "good"] if case["query"] == "q1" else ["wrong"],
        reranked=lambda case: ["good"] if case["query"] == "q1" else ["better"],
        k=2,
    )

    assert comparison["baseline"]["recallAtK"] == 0.5
    assert comparison["baseline"]["mrr"] == 0.25
    assert comparison["reranked"]["recallAtK"] == 1.0
    assert comparison["reranked"]["mrr"] == 1.0


def test_evaluate_rankings_rejects_an_empty_dataset():
    with pytest.raises(ValueError, match="at least one"):
        evaluate_rankings([], lambda _: [])


def test_benchmark_keeps_both_candidates_for_mrr_at_k_one():
    dataset = {
        "chunks": [
            {"id": "a", "doc_id": "one", "text": "first"},
            {"id": "b", "doc_id": "two", "text": "second"},
        ],
        "cases": [{"query": "question", "relevant_chunk_ids": ["b"]}],
    }
    embedder = Mock()
    embedder.encode.side_effect = [[[1, 0]], [[0, 1]], [1, 0]]
    reranker = Mock()
    reranker.predict.return_value = [0.1, 0.9]
    result = benchmark(dataset, embedder, reranker, 1)
    assert embedder.encode.call_count == 3
    reranker.predict.assert_called_once_with(
        [("question", "first"), ("question", "second")]
    )
    assert result["baseline"]["recallAtK"] == 0
    assert result["baseline"]["mrr"] == 0.5
    assert result["reranked"]["recallAtK"] == result["reranked"]["mrr"] == 1
