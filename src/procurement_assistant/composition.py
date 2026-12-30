from collections.abc import Generator
from contextlib import contextmanager

import chromadb

from procurement_assistant.config.vectorstore import VectorStoreSettings
from procurement_assistant.rag.vectorstore.factory import (
    create_chroma_vector_store,
)
from procurement_assistant.rag.vectorstore.protocol import VectorStore


@contextmanager
def open_vector_store(
    settings: VectorStoreSettings | None = None,
) -> Generator[VectorStore, None, None]:
    """Create and manage the lifecycle of the persistent vector store."""

    if settings is None:
        settings = VectorStoreSettings()

    client = chromadb.PersistentClient(
        path=str(settings.persist_directory),
    )

    try:
        vector_store = create_chroma_vector_store(
            client=client,
            settings=settings,
        )
        yield vector_store
    finally:
        client.close()
