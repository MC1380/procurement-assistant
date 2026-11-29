import pytest
from pydantic import ValidationError

from procurement_assistant.rag.ingestion.models import DocumentMetadata
from procurement_assistant.rag.retrieval.models import RetrievedChunk


@pytest.fixture
def valid_metadata():
    return DocumentMetadata(
        document_id="DS-MOTOR-001",
        document_version="1.0",
        document_type="product",
        knowledge_type="product_specific",
        category_key="INDUSTRIAL-MOTOR",
        source_type="synthetic",
        verification_status="unverified",
        language="en",
        sku="MOTOR-001",
        product_model="SIM-IM-7K5-4P",
    )


def test_retrieved_chunk_accepts_valid_data(valid_metadata):
    chunk = RetrievedChunk(
        chunk_id="DS-MOTOR-001:1.0:0",
        text="Rated Voltage: 400 V",
        metadata=valid_metadata,
        section="Technical Specifications",
        chunk_index=0,
        score=0.15,
        rank=1,
    )

    assert chunk.chunk_id == "DS-MOTOR-001:1.0:0"
    assert chunk.metadata.document_id == "DS-MOTOR-001"
    assert chunk.section == "Technical Specifications"
    assert chunk.chunk_index == 0
    assert chunk.rank == 1


def test_retrieved_chunk_requires_non_empty_text(valid_metadata):
    with pytest.raises(ValidationError):
        RetrievedChunk(
            chunk_id="DS-MOTOR-001:1.0:0",
            text="",
            metadata=valid_metadata,
            chunk_index=0,
            rank=1,
        )


@pytest.mark.parametrize("chunk_index", [-1])
def test_retrieved_chunk_rejects_negative_chunk_index(
    valid_metadata, chunk_index
):
    with pytest.raises(ValidationError):
        RetrievedChunk(
            chunk_id="DS-MOTOR-001:1.0:0",
            text="Rated Voltage: 400 V",
            metadata=valid_metadata,
            chunk_index=chunk_index,
            rank=1,
        )


def test_retrieved_chunk_requires_positive_rank(valid_metadata):
    with pytest.raises(ValidationError):
        RetrievedChunk(
            chunk_id="DS-MOTOR-001:1.0:0",
            text="Rated Voltage: 400 V",
            metadata=valid_metadata,
            chunk_index=0,
            rank=0,
        )