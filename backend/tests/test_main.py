import importlib.util
import sys
import types
from io import BytesIO
from pathlib import Path
from unittest.mock import MagicMock

import numpy as np
import pytest
from fastapi.testclient import TestClient
from pypdf import PdfWriter
from pypdf.errors import PdfReadError


@pytest.fixture
def backend(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)

    fake_models = types.ModuleType("sentence_transformers")
    fake_models.SentenceTransformer = MagicMock()
    fake_models.CrossEncoder = MagicMock()

    monkeypatch.setitem(
        sys.modules,
        "sentence_transformers",
        fake_models
    )

    main_path = Path(__file__).resolve().parents[1] / "main.py"

    spec = importlib.util.spec_from_file_location(
        "copilot_backend", main_path
    )
    module = importlib.util.module_from_spec(spec)

    monkeypatch.setitem(
        sys.modules, "copilot_backend", module
    )

    spec.loader.exec_module(module)

    return module


def test_health_check(backend):
    client = TestClient(backend.app)
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_create_chunk(backend):
    chunk = backend.create_chunk(
        "Artificial intelligence", "doc-1"
    )

    assert chunk["text"] == "Artificial intelligence"
    assert chunk["doc_id"] == "doc-1"
    assert chunk["id"]


def test_chunk_ids_are_unique(backend):
    first = backend.create_chunk("Text", "doc-1")
    second = backend.create_chunk("Text", "doc-1")

    assert first["id"] != second["id"]


def test_embed_text_returns_float32(backend):
    backend.model.encode.return_value = [
        [0.1, 0.2, 0.3]
    ]

    result = backend.embed_text(["Example"])

    assert isinstance(result, np.ndarray)
    assert result.dtype == np.float32
    assert result.shape == (1, 3)


def test_search_without_documents(backend):
    backend.model.encode.return_value = [
        0.1, 0.2, 0.3
    ]

    result = backend.search_multiple_chunks(
        "What is AI?", []
    )

    assert result == []


def test_search_unknown_document(backend):
    backend.model.encode.return_value = [
        0.1, 0.2, 0.3
    ]

    result = backend.search_multiple_chunks(
        "What is AI?", ["nonexistent-document"]
    )

    assert result == []


def test_search_reranks_candidates_before_taking_top_k(backend):
    class Index:
        def search(self, query_embedding, k):
            return np.array([[0.9, 0.8]]), np.array([[0, 1]])

    backend.model.encode.return_value = [0.1, 0.2, 0.3]
    backend.indexes["doc-1"] = Index()
    backend.doc_chunks["doc-1"] = [
        {"id": "less-relevant", "text": "A weak match", "page": 1},
        {"id": "relevant", "text": "The supporting evidence", "page": 2},
    ]
    backend.reranker.predict.return_value = [0.1, 0.9]

    result = backend.search_multiple_chunks("What supports the recommendation?", ["doc-1"], k=1)
    assert result == [backend.doc_chunks["doc-1"][1]]


def test_extract_text_from_valid_pdf(backend):
    pdf_path = Path(__file__).resolve().parents[1] / "test.pdf"

    text = backend.extract_text_from_pdf(pdf_path.read_bytes())

    assert "Hello PDF" in text


def test_extract_text_from_invalid_pdf(backend):
    with pytest.raises(PdfReadError):
        backend.extract_text_from_pdf(b"this is not a PDF document")


def test_extract_text_from_blank_pdf_page(backend):
    writer = PdfWriter()
    writer.add_blank_page(width=612, height=792)
    pdf_stream = BytesIO()
    writer.write(pdf_stream)

    text = backend.extract_text_from_pdf(pdf_stream.getvalue())

    assert text == ""


def test_extract_text_from_pdf_without_pages(backend):
    pdf_stream = BytesIO()
    PdfWriter().write(pdf_stream)

    text = backend.extract_text_from_pdf(pdf_stream.getvalue())

    assert text == ""
