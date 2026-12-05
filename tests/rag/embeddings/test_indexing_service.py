import pytest
from unittest.mock import create_autospec

from procurement_assistant.rag.embeddings.embedding_service import (
    EmbeddingService,
)
from procurement_assistant.rag.embeddings.indexing_service import (
    EmbeddingIndexingService,
)
from procurement_assistant.rag.embeddings.models import EmbeddedChunk
from procurement_assistant.rag.ingestion.models import (
    DocumentChunk,
    DocumentMetadata,
)


@pytest.fixture
def document_chunks() -> list[DocumentChunk]:
    metadata = DocumentMetadata(
        document_id="MOTOR-001",
        document_version="v1",
        document_type="technical",
        knowledge_type="product_specific",
        category_key="motor",
        source_type="internal",
        verification_status="unverified",
        language="en",
        sku="SIM-IM-7K5-4P",
    )

    return [
        DocumentChunk(
            content="Motor power is 7.5 kW.",
            metadata=metadata,
            section="Specifications",
            chunk_index=0,
        ),
        DocumentChunk(
            content="Motor speed is 1500 RPM.",
            metadata=metadata,
            section="Specifications",
            chunk_index=1,
        ),
    ]


def test_embed_chunks_raises_error_when_chunks_are_empty():
    embedding_service = create_autospec(
        EmbeddingService,
        instance=True,
    )
    service = EmbeddingIndexingService(embedding_service)

    with pytest.raises(ValueError, match="chunks cannot be empty."):
        service.embed_chunks([])

    embedding_service.embed_documents.assert_not_called()


def test_embed_chunks_calls_embedding_service_with_chunk_contents(
    document_chunks: list[DocumentChunk],
):
    embedding_service = create_autospec(
        EmbeddingService,
        instance=True,
    )
    embedding_service.embed_documents.return_value = [
        [0.1, 0.2, 0.3],
        [0.4, 0.5, 0.6],
    ]

    service = EmbeddingIndexingService(embedding_service)

    service.embed_chunks(document_chunks)

    embedding_service.embed_documents.assert_called_once_with(
        [
            "Motor power is 7.5 kW.",
            "Motor speed is 1500 RPM.",
        ]
    )


def test_embed_chunks_returns_embedded_chunks_in_correct_order(
    document_chunks: list[DocumentChunk],
):
    embeddings = [
        [0.1, 0.2, 0.3],
        [0.4, 0.5, 0.6],
    ]

    embedding_service = create_autospec(
        EmbeddingService,
        instance=True,
    )
    embedding_service.embed_documents.return_value = embeddings

    service = EmbeddingIndexingService(embedding_service)

    result = service.embed_chunks(document_chunks)

    assert isinstance(result, list)
    assert len(result) == 2

    assert all(isinstance(item, EmbeddedChunk) for item in result)

    assert result[0].chunk == document_chunks[0]
    assert result[0].embedding == embeddings[0]

    assert result[1].chunk == document_chunks[1]
    assert result[1].embedding == embeddings[1]


def test_embed_chunks_propagates_embedding_service_error(
    document_chunks: list[DocumentChunk],
):
    error = RuntimeError("Embedding service is unavailable.")

    embedding_service = create_autospec(
        EmbeddingService,
        instance=True,
    )
    embedding_service.embed_documents.side_effect = error

    service = EmbeddingIndexingService(embedding_service)

    with pytest.raises(RuntimeError) as exc_info:
        service.embed_chunks(document_chunks)

    assert exc_info.value is error


def test_embed_chunks_raises_error_when_embedding_count_does_not_match(
    document_chunks: list[DocumentChunk],
):
    embedding_service = create_autospec(
        EmbeddingService,
        instance=True,
    )
    embedding_service.embed_documents.return_value = [
        [0.1, 0.2, 0.3],
    ]

    service = EmbeddingIndexingService(embedding_service)

    with pytest.raises(ValueError):
        service.embed_chunks(document_chunks)
