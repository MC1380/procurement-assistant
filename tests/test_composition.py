from unittest.mock import create_autospec, patch

import chromadb.api.client
import pytest

from procurement_assistant.config.vectorstore import VectorStoreSettings
from procurement_assistant.composition import open_vector_store
from procurement_assistant.rag.vectorstore.protocol import VectorStore


def test_open_vector_store_creates_client_and_closes_it():
    client = create_autospec(
        chromadb.api.client.Client,
        instance=True,
    )
    vector_store = create_autospec(
        VectorStore,
        instance=True,
    )

    settings = VectorStoreSettings(
        persist_directory="test-data/chromadb",
        collection_name="test-collection",
    )

    with (
        patch(
            "procurement_assistant.composition.chromadb.PersistentClient",
            return_value=client,
        ) as client_factory,
        patch(
            "procurement_assistant.composition.create_chroma_vector_store",
            return_value=vector_store,
        ) as vector_store_factory,
    ):
        with open_vector_store(settings) as result:
            assert result is vector_store

        client_factory.assert_called_once_with(
            path=str(settings.persist_directory),
        )

        vector_store_factory.assert_called_once_with(
            client=client,
            settings=settings,
        )

        client.close.assert_called_once()


def test_open_vector_store_closes_client_when_creation_fails():
    client = create_autospec(
        chromadb.api.client.Client,
        instance=True,
    )

    settings = VectorStoreSettings(
        persist_directory="test-data/chromadb",
        collection_name="test-collection",
    )

    with (
        patch(
            "procurement_assistant.composition.chromadb.PersistentClient",
            return_value=client,
        ),
        patch(
            "procurement_assistant.composition.create_chroma_vector_store",
            side_effect=RuntimeError("Collection creation failed"),
        ),
    ):
        with pytest.raises(
            RuntimeError,
            match="Collection creation failed",
        ):
            with open_vector_store(settings):
                pass

    client.close.assert_called_once()
