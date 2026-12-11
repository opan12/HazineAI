import builtins
from collections.abc import Sequence

import pytest

from backend.app.application.services.embedding_service import EmbeddingService


class FakeEmbeddingArray:
    def __init__(self, values: list[list[float]]) -> None:
        self.values = values

    def tolist(self) -> list[list[float]]:
        return self.values


class FakeEmbeddingModel:
    def __init__(self) -> None:
        self.call_count = 0
        self.received_texts: list[str] = []

    def encode(
        self,
        texts: Sequence[str],
        *,
        normalize_embeddings: bool,
        convert_to_numpy: bool,
        show_progress_bar: bool,
    ) -> FakeEmbeddingArray:
        self.call_count += 1
        self.received_texts = list(texts)
        assert normalize_embeddings is True
        assert convert_to_numpy is True
        assert show_progress_bar is False
        return FakeEmbeddingArray(
            [[float(index)] for index, _ in enumerate(texts)]
        )


def test_embed_documents_uses_injected_model():
    model = FakeEmbeddingModel()
    service = EmbeddingService(model_name="test-model", model=model)

    result = service.embed_documents(["ilk metin", "ikinci metin"])

    assert result == [[0.0], [1.0]]
    assert model.received_texts == ["ilk metin", "ikinci metin"]


def test_embed_query_returns_single_embedding_vector():
    service = EmbeddingService(model_name="test-model", model=FakeEmbeddingModel())

    result = service.embed_query("nakit akışı")

    assert result == [0.0]


def test_injected_model_is_reused():
    model = FakeEmbeddingModel()
    service = EmbeddingService(model_name="test-model", model=model)

    service.embed_documents(["ilk metin"])
    service.embed_query("ikinci metin")

    assert model.call_count == 2
    assert service._get_model() is model


def test_missing_sentence_transformers_dependency_is_reported(monkeypatch):
    original_import = builtins.__import__

    def blocked_import(name, *args, **kwargs):
        if name == "sentence_transformers":
            raise ImportError("dependency missing")
        return original_import(name, *args, **kwargs)

    monkeypatch.setattr(builtins, "__import__", blocked_import)
    service = EmbeddingService(model_name="test-model")

    with pytest.raises(RuntimeError, match="sentence-transformers"):
        service._get_model()


def test_embed_query_rejects_blank_text():
    service = EmbeddingService(model_name="test-model", model=FakeEmbeddingModel())

    with pytest.raises(ValueError, match="boş olamaz"):
        service.embed_query("   ")


def test_embed_documents_rejects_blank_document():
    service = EmbeddingService(model_name="test-model", model=FakeEmbeddingModel())

    with pytest.raises(ValueError, match="boş olamaz"):
        service.embed_documents(["geçerli", ""])


def test_embedding_vectors_must_have_consistent_dimensions():
    with pytest.raises(RuntimeError, match="boyutları eşleşmiyor"):
        EmbeddingService._validate_embedding_vectors(
            [[0.0, 1.0], [2.0]],
            expected_count=2,
        )


def test_embedding_vectors_must_not_be_empty():
    with pytest.raises(RuntimeError, match="vektörü boş olamaz"):
        EmbeddingService._validate_embedding_vectors(
            [[]],
            expected_count=1,
        )


def test_embedding_values_must_be_convertible_to_float():
    with pytest.raises(ValueError):
        EmbeddingService._validate_embedding_vectors(
            [["not-a-number"]],  # type: ignore[list-item]
            expected_count=1,
        )


def test_embedding_service_rejects_empty_model_name():
    with pytest.raises(ValueError, match="Embedding model adı boş olamaz"):
        EmbeddingService(model_name=" ")


def test_embed_documents_rejects_non_string_input():
    service = EmbeddingService(model_name="test-model", model=FakeEmbeddingModel())

    with pytest.raises(TypeError, match="yalnızca string"):
        service.embed_documents(["geçerli", 123])  # type: ignore[list-item]


def test_embed_documents_returns_empty_for_empty_sequence():
    model = FakeEmbeddingModel()
    service = EmbeddingService(model_name="test-model", model=model)

    assert service.embed_documents([]) == []
    assert model.call_count == 0


def test_embedding_vectors_must_match_document_count():
    with pytest.raises(RuntimeError, match="metin sayısı"):
        EmbeddingService._validate_embedding_vectors(
            [[0.0]],
            expected_count=2,
        )


def test_embed_query_rejects_non_string_input():
    service = EmbeddingService(model_name="test-model", model=FakeEmbeddingModel())

    with pytest.raises(TypeError, match="Sorgu metni"):
        service.embed_query(123)  # type: ignore[arg-type]
