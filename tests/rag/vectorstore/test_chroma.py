import pytest
import chromadb
from unittest.mock import create_autospec
from pydantic import ValidationError

from procurement_assistant.rag.vectorstore.chroma import ChromaVectorStore
from procurement_assistant.rag.embeddings.models import EmbeddedChunk
from procurement_assistant.rag.ingestion.models import (
    DocumentChunk,
    DocumentMetadata,
)
from procurement_assistant.rag.retrieval.models import MetadataFilter

@pytest.fixture
def collection():
    return create_autospec(
        chromadb.Collection,
        instance=True,
    )


@pytest.fixture
def vector_store(collection):
    return ChromaVectorStore(collection)


@pytest.fixture
def embedded_chunks() -> list[EmbeddedChunk]:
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
        EmbeddedChunk(
            chunk=DocumentChunk(
                content="Motor power is 7.5 kW.",
                metadata=metadata,
                section="Specifications",
                chunk_index=0,
            ),
            embedding=[0.1, 0.2, 0.3],
        ),
        EmbeddedChunk(
            chunk=DocumentChunk(
                content="Motor speed is 1500 RPM.",
                metadata=metadata,
                section="Specifications",
                chunk_index=1,
            ),
            embedding=[0.4, 0.5, 0.6],
        ),
    ]


@pytest.fixture
def real_vector_store():
    client = chromadb.EphemeralClient()
    collection = client.create_collection(
        name="integration-test-collection",
    )

    yield ChromaVectorStore(collection), collection

    client.delete_collection(
        name="integration-test-collection",
    )


def test_add_returns_empty_result_when_chunks_are_empty(
    vector_store,
    collection,
):
    result = vector_store.add([])

    assert result.added_chunk_ids == []
    assert result.batch_duplicate_chunk_ids == []
    assert result.existing_chunk_ids == []

    collection.get.assert_not_called()
    collection.add.assert_not_called()


def test_add_stores_new_chunks_in_collection(
    vector_store,
    collection,
    embedded_chunks,
):
    collection.get.return_value = {"ids": []}

    result = vector_store.add(embedded_chunks)

    assert result.added_chunk_ids == [
        "MOTOR-001:v1:0",
        "MOTOR-001:v1:1",
    ]
    assert result.batch_duplicate_chunk_ids == []
    assert result.existing_chunk_ids == []

    collection.get.assert_called_once_with(
        ids=[
            "MOTOR-001:v1:0",
            "MOTOR-001:v1:1",
        ]
    )

    collection.add.assert_called_once_with(
        ids=[
            "MOTOR-001:v1:0",
            "MOTOR-001:v1:1",
        ],
        embeddings=[
            [0.1, 0.2, 0.3],
            [0.4, 0.5, 0.6],
        ],
        documents=[
            "Motor power is 7.5 kW.",
            "Motor speed is 1500 RPM.",
        ],
        metadatas=[
            {
                "document_id": "MOTOR-001",
                "document_version": "v1",
                "document_type": "technical",
                "knowledge_type": "product_specific",
                "category_key": "motor",
                "source_type": "internal",
                "verification_status": "unverified",
                "language": "en",
                "sku": "SIM-IM-7K5-4P",
                "section": "Specifications",
                "chunk_index": 0,
            },
            {
                "document_id": "MOTOR-001",
                "document_version": "v1",
                "document_type": "technical",
                "knowledge_type": "product_specific",
                "category_key": "motor",
                "source_type": "internal",
                "verification_status": "unverified",
                "language": "en",
                "sku": "SIM-IM-7K5-4P",
                "section": "Specifications",
                "chunk_index": 1,
            },
        ],
    )


def test_search_retrieves_chunks_from_real_chroma(
    real_vector_store,
    embedded_chunks,
):
    vector_store, _ = real_vector_store

    vector_store.add(embedded_chunks)

    results = vector_store.search(
        query_embedding=[0.1, 0.2, 0.3],
        k=2,
    )

    assert len(results) == 2

    assert results[0].chunk_id == "MOTOR-001:v1:0"
    assert results[0].text == "Motor power is 7.5 kW."
    assert results[0].metadata.sku == "SIM-IM-7K5-4P"
    assert results[0].section == "Specifications"
    assert results[0].chunk_index == 0
    assert results[0].rank == 1
    assert results[0].score == pytest.approx(0.0)

    assert results[1].chunk_id == "MOTOR-001:v1:1"
    assert results[1].text == "Motor speed is 1500 RPM."
    assert results[1].rank == 2

    filtered_results = vector_store.search(
        query_embedding=[0.1, 0.2, 0.3],
        k=2,
        filters=MetadataFilter(sku="UNKNOWN-SKU"),
    )

    assert filtered_results == []


def test_search_applies_metadata_filter_in_real_chroma(
    real_vector_store,
    embedded_chunks,
):
    vector_store , _ = real_vector_store

    bearing_metadata = DocumentMetadata(
        document_id="BEARING-002",
        document_version="v1",
        document_type="technical",
        knowledge_type="product_specific",
        category_key="bearing",
        source_type="internal",
        verification_status="unverified",
        language="en",
        sku="SIM-BRG-6205",
    )

    bearing_chunk = EmbeddedChunk(
        chunk=DocumentChunk(
            content="Bearing inner diameter is 25 mm.",
            metadata=bearing_metadata,
            section="Specifications",
            chunk_index=0,
        ),
        embedding=[0.7, 0.8, 0.9],
    )

    vector_store.add([
        *embedded_chunks,
        bearing_chunk,
    ])

    motor_results = vector_store.search(
        query_embedding=[0.1, 0.2, 0.3],
        k=3,
        filters=MetadataFilter(sku="SIM-IM-7K5-4P"),
    )

    assert len(motor_results) == 2
    assert {
        result.chunk_id for result in motor_results
    } == {
        "MOTOR-001:v1:0",
        "MOTOR-001:v1:1",
    }
    assert all(
        result.metadata.sku == "SIM-IM-7K5-4P"
        for result in motor_results
    )

    bearing_results = vector_store.search(
        query_embedding=[0.1, 0.2, 0.3],
        k=3,
        filters=MetadataFilter(sku="SIM-BRG-6205"),
    )

    assert len(bearing_results) == 1
    assert bearing_results[0].chunk_id == "BEARING-002:v1:0"
    assert bearing_results[0].metadata.sku == "SIM-BRG-6205"


def test_add_reports_batch_duplicates_and_stores_first_occurrence(
    vector_store,
    collection,
    embedded_chunks,
):
    first_chunk = embedded_chunks[0]
    duplicate_chunk = first_chunk.model_copy(
        update={
            "chunk": first_chunk.chunk.model_copy(
                update={"content": "Modified content."}
            )
        }
    )

    collection.get.return_value = {"ids": []}

    result = vector_store.add(
        [
            first_chunk,
            duplicate_chunk,
            duplicate_chunk,
        ]
    )

    assert result.added_chunk_ids == ["MOTOR-001:v1:0"]
    assert result.batch_duplicate_chunk_ids == ["MOTOR-001:v1:0"]
    assert result.existing_chunk_ids == []

    collection.add.assert_called_once()

    add_kwargs = collection.add.call_args.kwargs

    assert add_kwargs["ids"] == ["MOTOR-001:v1:0"]
    assert add_kwargs["documents"] == [
        "Motor power is 7.5 kW."
    ]


def test_add_reports_existing_chunks_without_adding_them(
    vector_store,
    collection,
    embedded_chunks,
):
    collection.get.return_value = {
        "ids": ["MOTOR-001:v1:0"]
    }

    result = vector_store.add(embedded_chunks)

    assert result.added_chunk_ids == ["MOTOR-001:v1:1"]
    assert result.batch_duplicate_chunk_ids == []
    assert result.existing_chunk_ids == ["MOTOR-001:v1:0"]

    collection.get.assert_called_once_with(
        ids=[
            "MOTOR-001:v1:0",
            "MOTOR-001:v1:1",
        ]
    )

    collection.add.assert_called_once()

    add_kwargs = collection.add.call_args.kwargs

    assert add_kwargs["ids"] == ["MOTOR-001:v1:1"]
    assert add_kwargs["documents"] == [
        "Motor speed is 1500 RPM."
    ]


def test_add_reports_batch_duplicates_and_existing_chunks_independently(
    vector_store,
    collection,
    embedded_chunks,
):
    first_chunk = embedded_chunks[0]
    second_chunk = embedded_chunks[1]

    collection.get.return_value = {
        "ids": ["MOTOR-001:v1:0"]
    }

    result = vector_store.add(
        [
            first_chunk,
            first_chunk,
            second_chunk,
        ]
    )

    assert result.added_chunk_ids == ["MOTOR-001:v1:1"]

    assert result.batch_duplicate_chunk_ids == [
        "MOTOR-001:v1:0"
    ]

    assert result.existing_chunk_ids == [
        "MOTOR-001:v1:0"
    ]

    collection.add.assert_called_once()

    add_kwargs = collection.add.call_args.kwargs

    assert add_kwargs["ids"] == ["MOTOR-001:v1:1"]
    assert add_kwargs["documents"] == [
        "Motor speed is 1500 RPM."
    ]


def test_add_does_not_call_collection_add_when_all_chunks_exist(
    vector_store,
    collection,
    embedded_chunks,
):
    collection.get.return_value = {
        "ids": [
            "MOTOR-001:v1:0",
            "MOTOR-001:v1:1",
        ]
    }

    result = vector_store.add(embedded_chunks)

    assert result.added_chunk_ids == []
    assert result.batch_duplicate_chunk_ids == []
    assert result.existing_chunk_ids == [
        "MOTOR-001:v1:0",
        "MOTOR-001:v1:1",
    ]

    collection.add.assert_not_called()


def test_add_stores_chunks_in_real_chroma(
    real_vector_store,
    embedded_chunks,
):
    vector_store, collection = real_vector_store

    result = vector_store.add(embedded_chunks)

    assert result.added_chunk_ids == [
        "MOTOR-001:v1:0",
        "MOTOR-001:v1:1",
    ]
    assert result.batch_duplicate_chunk_ids == []
    assert result.existing_chunk_ids == []

    stored = collection.get(
        ids=[
            "MOTOR-001:v1:0",
            "MOTOR-001:v1:1",
        ]
    )

    assert stored["ids"] == [
        "MOTOR-001:v1:0",
        "MOTOR-001:v1:1",
    ]

    assert stored["documents"] == [
        "Motor power is 7.5 kW.",
        "Motor speed is 1500 RPM.",
    ]

    # Verify that a second add does not overwrite existing chunks.
    second_result = vector_store.add(embedded_chunks)

    assert second_result.added_chunk_ids == []
    assert second_result.existing_chunk_ids == [
        "MOTOR-001:v1:0",
        "MOTOR-001:v1:1",
    ]


def test_search_returns_retrieved_chunks(
    vector_store,
    collection,
):
    collection.query.return_value = {
        "ids": [
            [
                "MOTOR-001:v1:0",
                "MOTOR-001:v1:1",
            ]
        ],
        "documents": [
            [
                "Motor power is 7.5 kW.",
                "Motor speed is 1500 RPM.",
            ]
        ],
        "metadatas": [
            [
                {
                    "document_id": "MOTOR-001",
                    "document_version": "v1",
                    "document_type": "technical",
                    "knowledge_type": "product_specific",
                    "category_key": "motor",
                    "source_type": "internal",
                    "verification_status": "unverified",
                    "language": "en",
                    "sku": "SIM-IM-7K5-4P",
                    "section": "Specifications",
                    "chunk_index": 0,
                },
                {
                    "document_id": "MOTOR-001",
                    "document_version": "v1",
                    "document_type": "technical",
                    "knowledge_type": "product_specific",
                    "category_key": "motor",
                    "source_type": "internal",
                    "verification_status": "unverified",
                    "language": "en",
                    "sku": "SIM-IM-7K5-4P",
                    "section": "Specifications",
                    "chunk_index": 1,
                },
            ]
        ],
        "distances": [[0.12, 0.35]],
    }

    query_embedding = [0.1, 0.2, 0.3]

    results = vector_store.search(
        query_embedding=query_embedding,
        k=2,
    )

    collection.query.assert_called_once_with(
        query_embeddings=[query_embedding],
        n_results=2,
        include=["documents", "metadatas", "distances"],
    )

    assert len(results) == 2

    assert results[0].chunk_id == "MOTOR-001:v1:0"
    assert results[0].text == "Motor power is 7.5 kW."
    assert results[0].metadata.category_key == "motor"
    assert results[0].section == "Specifications"
    assert results[0].chunk_index == 0
    assert results[0].score == 0.12
    assert results[0].rank == 1

    assert results[1].chunk_id == "MOTOR-001:v1:1"
    assert results[1].text == "Motor speed is 1500 RPM."
    assert results[1].chunk_index == 1
    assert results[1].score == 0.35
    assert results[1].rank == 2


def test_search_returns_empty_list_when_no_results(
    vector_store,
    collection,
):
    collection.query.return_value = {
        "ids": [[]],
        "documents": [[]],
        "metadatas": [[]],
        "distances": [[]],
    }

    results = vector_store.search(
        query_embedding=[0.1, 0.2, 0.3],
        k=5,
    )

    assert results == []


@pytest.mark.parametrize("k", [0, -1])
def test_search_raises_value_error_when_k_is_not_positive(
    vector_store,
    collection,
    k,
):
    with pytest.raises(
        ValueError,
        match="k must be greater than zero",
    ):
        vector_store.search(
            query_embedding=[0.1, 0.2, 0.3],
            k=k,
        )

    collection.query.assert_not_called()


def test_search_applies_single_metadata_filter(
    vector_store,
    collection,
):
    collection.query.return_value = {
        "ids": [[]],
        "documents": [[]],
        "metadatas": [[]],
        "distances": [[]],
    }

    vector_store.search(
        query_embedding=[0.1, 0.2, 0.3],
        k=2,
        filters=MetadataFilter(
            sku="SIM-IM-7K5-4P",
        ),
    )

    collection.query.assert_called_once_with(
        query_embeddings=[[0.1, 0.2, 0.3]],
        n_results=2,
        include=["documents", "metadatas", "distances"],
        where={"sku": "SIM-IM-7K5-4P"},
    )


def test_search_applies_multiple_metadata_filters_with_and(
    vector_store,
    collection,
):
    collection.query.return_value = {
        "ids": [[]],
        "documents": [[]],
        "metadatas": [[]],
        "distances": [[]],
    }

    vector_store.search(
        query_embedding=[0.1, 0.2, 0.3],
        k=2,
        filters=MetadataFilter(
            category_key="motor",
            sku="SIM-IM-7K5-4P",
        ),
    )

    collection.query.assert_called_once_with(
        query_embeddings=[[0.1, 0.2, 0.3]],
        n_results=2,
        include=["documents", "metadatas", "distances"],
        where={
            "$and": [
                {"category_key": "motor"},
                {"sku": "SIM-IM-7K5-4P"},
            ]
        },
    )


def test_search_does_not_apply_empty_metadata_filter(
    vector_store,
    collection,
):
    collection.query.return_value = {
        "ids": [[]],
        "documents": [[]],
        "metadatas": [[]],
        "distances": [[]],
    }

    vector_store.search(
        query_embedding=[0.1, 0.2, 0.3],
        k=2,
        filters=MetadataFilter(),
    )

    collection.query.assert_called_once_with(
        query_embeddings=[[0.1, 0.2, 0.3]],
        n_results=2,
        include=["documents", "metadatas", "distances"],
    )


def test_search_raises_validation_error_when_metadata_is_invalid(
    vector_store,
    collection,
):
    collection.query.return_value = {
        "ids": [["MOTOR-001:v1:0"]],
        "documents": [["Motor power is 7.5 kW."]],
        "metadatas": [
            [
                {
                    "document_id": "MOTOR-001",
                    "document_version": "v1",
                    # document_type is intentionally missing
                    "knowledge_type": "product_specific",
                    "category_key": "motor",
                    "source_type": "internal",
                    "verification_status": "unverified",
                    "language": "en",
                    "chunk_index": 0,
                }
            ]
        ],
        "distances": [[0.12]],
    }

    with pytest.raises(ValidationError):
        vector_store.search(
            query_embedding=[0.1, 0.2, 0.3],
            k=2,
        )


def test_search_raises_value_error_when_result_arrays_have_different_lengths(
    vector_store,
    collection,
):
    collection.query.return_value = {
        "ids": [["MOTOR-001:v1:0", "MOTOR-001:v1:1"]],
        "documents": [["Motor power is 7.5 kW."]],
        "metadatas": [
            [
                {
                    "document_id": "MOTOR-001",
                    "document_version": "v1",
                    "document_type": "technical",
                    "knowledge_type": "product_specific",
                    "category_key": "motor",
                    "source_type": "internal",
                    "verification_status": "unverified",
                    "language": "en",
                    "sku": "SIM-IM-7K5-4P",
                    "section": "Specifications",
                    "chunk_index": 0,
                }
            ]
        ],
        "distances": [[0.12]],
    }

    with pytest.raises(ValueError):
        vector_store.search(
            query_embedding=[0.1, 0.2, 0.3],
            k=2,
        )


def test_delete_removes_existing_chunk(
    real_vector_store,
    embedded_chunks,
):
    vector_store, collection = real_vector_store
    chunk_id = embedded_chunks[0].chunk.chunk_id

    vector_store.add([embedded_chunks[0]])

    vector_store.delete(chunk_id)

    stored = collection.get(ids=[chunk_id])
    assert stored["ids"] == []


def test_delete_does_not_raise_error_when_chunk_does_not_exist(
    real_vector_store,
):
    vector_store, collection = real_vector_store
    chunk_id = "UNKNOWN-ID"

    vector_store.delete(chunk_id)

    stored = collection.get(ids=[chunk_id])
    assert stored["ids"] == []


def test_delete_calls_collection_delete_with_chunk_id(
    vector_store,
    collection,
):
    chunk_id = "MOTOR-001:v1:0"

    vector_store.delete(chunk_id)

    collection.delete.assert_called_once_with(
        ids=[chunk_id]
    )