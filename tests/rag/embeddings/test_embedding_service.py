import pytest

from unittest.mock import create_autospec

from langchain_core.embeddings import Embeddings

from procurement_assistant.rag.embeddings.embedding_service import (
    EmbeddingService,
)


class FakeEmbeddings(Embeddings):
    """A fake embedding provider for unit testing."""

    def embed_documents(
        self,
        texts: list[str],
    ) -> list[list[float]]:
        return [[0.1, 0.2, 0.3] for _ in texts]

    def embed_query(
        self,
        text: str,
    ) -> list[float]:
        return [0.4, 0.5, 0.6]


def test_embed_documents_returns_vectors():
    model = FakeEmbeddings()
    service = EmbeddingService(
        model=model,
        expected_dimensions=3,
    )

    result = service.embed_documents(
        ["Industrial motor", "Industrial pump"]
    )

    assert result == [
        [0.1, 0.2, 0.3],
        [0.1, 0.2, 0.3],
    ]


def test_embed_query_returns_vector():
    model = FakeEmbeddings()
    service = EmbeddingService(
        model=model,
        expected_dimensions=3,
    )

    result = service.embed_query("Industrial motor")

    assert result == [0.4, 0.5, 0.6]


def test_embed_query_delegates_to_model():
    model = create_autospec(
        Embeddings,
        instance=True,
    )
    model.embed_query.return_value = [0.4, 0.5, 0.6]

    service = EmbeddingService(
        model=model,
        expected_dimensions=3,
    )

    result = service.embed_query("industrial motor")

    assert result == [0.4, 0.5, 0.6]

    model.embed_query.assert_called_once_with(
        "industrial motor"
    )


def test_embed_documents_raises_error_when_vector_dimensions_are_invalid():
    model = create_autospec(
        Embeddings,
        instance=True,
    )
    model.embed_documents.return_value = [
        [0.1, 0.2, 0.3],
        [0.1,0.2],
    ]

    service = EmbeddingService(
        model=model,
        expected_dimensions=3,
    )

    with pytest.raises(ValueError):
        service.embed_documents(
            ["Industrial motor", "Industrial pump"]
        )


def test_embed_documents_raises_error_when_dimensions_are_invalid():
    model = create_autospec(
        Embeddings,
        instance=True,
    )
    model.embed_documents.return_value = [
        [0.1, 0.2],
    ]

    service = EmbeddingService(
        model=model,
        expected_dimensions=3,
    )

    with pytest.raises(ValueError):
        service.embed_documents(["Industrial motor"])


def test_embed_query_raises_error_when_dimensions_are_invalid():
    model = create_autospec(
        Embeddings,
        instance=True,
    )
    model.embed_query.return_value = [0.1, 0.2]

    service = EmbeddingService(
        model=model,
        expected_dimensions=3,
    )

    with pytest.raises(ValueError):
        service.embed_query("Industrial motor")


def test_embed_documents_raises_error_when_vector_contains_nan():
    model = create_autospec(
        Embeddings,
        instance=True,
    )
    model.embed_documents.return_value = [
        [0.1, float("nan"), 0.3],
    ]

    service = EmbeddingService(
        model=model,
        expected_dimensions=3,
    )

    with pytest.raises(ValueError):
        service.embed_documents(["Industrial motor"])


def test_embed_query_raises_error_when_vector_contains_infinity():
    model = create_autospec(
        Embeddings,
        instance=True,
    )
    model.embed_query.return_value = [
        0.1,
        float("inf"),
        0.3,
    ]

    service = EmbeddingService(
        model=model,
        expected_dimensions=3,
    )

    with pytest.raises(ValueError):
        service.embed_query("Industrial motor")


@pytest.mark.parametrize("dimensions", [0, -1])
def test_init_raises_error_when_expected_dimensions_are_invalid(
    dimensions: int,
):
    model = FakeEmbeddings()

    with pytest.raises(ValueError,
                       match="expected_dimensions must be greater than zero."):
        EmbeddingService(
            model=model,
            expected_dimensions=dimensions,
        )


def test_embed_documents_raises_index_of_invalid_vector():
    model = create_autospec(
        Embeddings,
        instance=True,
    )
    model.embed_documents.return_value = [
        [0.1, 0.4, 0.5],
        [0.1, 0.5],
    ]

    service = EmbeddingService(
        model=model,
        expected_dimensions=3,
    )

    with pytest.raises(
        ValueError,
        match=r"Invalid embedding dimensions at index 1: expected 3, received 2.",
    ):
        service.embed_documents(
            ["Industrial motor", "Industrial pump"]
        )



def test_embed_documents_propagates_provider_error():
    model = create_autospec(
        Embeddings,
        instance=True,
    )
    model.embed_documents.side_effect = RuntimeError(
        "Provider is unavailable."
    )

    service = EmbeddingService(
        model=model,
        expected_dimensions=3,
    )

    with pytest.raises(
        RuntimeError,
        match="Provider is unavailable.",
    ):
        service.embed_documents(["Industrial motor"])
