"""Retrieval stages shared by chat and the retrieval benchmark."""

import numpy as np

EMBEDDER = "sentence-transformers/all-MiniLM-L6-v2"
RERANKER = "cross-encoder/ms-marco-MiniLM-L-6-v2"


def semantic_candidates(question, doc_ids, indexes, chunks, embedder):
    """Return (inner product, chunk) candidates in document and FAISS order."""
    embedding = embedder.encode(question, normalize_embeddings=True)
    query = np.asarray([embedding], dtype="float32")
    candidates = []
    for doc_id in doc_ids:
        if doc_id in indexes:
            scores, indices = indexes[doc_id].search(query, 10)
            candidates.extend(
                (float(score), chunks[doc_id][i])
                for score, i in zip(scores[0], indices[0], strict=True)
                if 0 <= i < len(chunks[doc_id])
            )
    return candidates


def rerank(question, candidates, reranker):
    if not candidates:
        return []
    chunks = [chunk for _, chunk in candidates]
    scores = reranker.predict([(question, chunk["text"]) for chunk in chunks])
    ranked = sorted(
        zip(scores, chunks, strict=True), key=lambda pair: pair[0], reverse=True
    )
    return [chunk for _, chunk in ranked]
