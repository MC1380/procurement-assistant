from unittest.mock import create_autospec, patch

import chromadb

from procurement_assistant.config.vectorstore import VectorStoreSettings
from procurement_assistant.rag.vectorstore.chroma import ChromaVectorStore
from procurement_assistant.rag.vectorstore.factory import (
    create_chroma_vector_store,
)


def test_create_chroma_vector_store_creates_collection_and_adapter():
    client = create_autospec(
        chromadb.ClientAPI,
        instance=True,
    )
    collection = create_autospec(
        chromadb.Collection,
        instance=True,
    )
    client.get_or_create_collection.return_value = collection

    settings = VectorStoreSettings(
        collection_name="test-collection",
        distance_metric="cosine",
    )

    with patch(
        "procurement_assistant.rag.vectorstore.factory.ChromaVectorStore"
    ) as adapter_factory:
        result = create_chroma_vector_store(
            client=client,
            settings=settings,
        )

    client.get_or_create_collection.assert_called_once_with(
        name="test-collection",
        configuration={
            "hnsw": {
                "space": "cosine",
            }
        },
    )

    adapter_factory.assert_called_once_with(
        collection=collection,
    )

    assert result is adapter_factory.return_value


def test_create_chroma_vector_store_with_real_client():
    client = chromadb.EphemeralClient()

    settings = VectorStoreSettings(
        collection_name="factory-integration-test",
        distance_metric="cosine",
    )

    vector_store = create_chroma_vector_store(
        client=client,
        settings=settings,
    )

    assert isinstance(vector_store, ChromaVectorStore)

    collection = client.get_collection(
        name="factory-integration-test",
    )

    assert collection.configuration["hnsw"]["space"] == "cosine"
