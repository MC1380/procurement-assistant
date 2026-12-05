import pytest
from pydantic import ValidationError

from procurement_assistant.rag.embeddings.models import EmbeddedChunk
from procurement_assistant.rag.ingestion.models import (
    DocumentChunk,
    DocumentMetadata,
)


@pytest.fixture
def document_chunk():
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

    return DocumentChunk(
        content="Motor power is 7.5 kW.",
        metadata=metadata,
        section="Specifications",
        chunk_index=0,
    )


def test_embedded_chunk_accepts_valid_data(document_chunk):
    embedding = [0.1, 0.2, 0.3]

    result = EmbeddedChunk(
        chunk=document_chunk,
        embedding=embedding,
    )

    assert result.chunk == document_chunk
    assert result.embedding == embedding


def test_embedded_chunk_rejects_empty_embedding(document_chunk):
    with pytest.raises(ValidationError):
        EmbeddedChunk(
            chunk=document_chunk,
            embedding=[],
        )


def test_embedded_chunk_rejects_extra_fields(document_chunk):
    with pytest.raises(ValidationError):
        EmbeddedChunk(
            chunk=document_chunk,
            embedding=[0.1, 0.2, 0.3],
            unexpected_field="invalid",
        )