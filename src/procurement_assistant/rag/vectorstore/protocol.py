from typing import Protocol

from procurement_assistant.rag.embeddings.models import EmbeddedChunk
from procurement_assistant.rag.retrieval.models import (
    AddResult,
    MetadataFilter,
    RetrievedChunk,
)


class VectorStore(Protocol):
    """Contract for vector storage and retrieval operations."""

    def add(self, chunks: list[EmbeddedChunk]) -> AddResult:
        """Add non-duplicate embedded chunks and report the outcome."""
        ...

    def search(
        self,
        query_embedding: list[float],
        k: int,
        filters: MetadataFilter | None = None,
    ) -> list[RetrievedChunk]:
        """Retrieve the most relevant chunks matching optional metadata filters."""
        ...

    def delete(self, chunk_id: str) -> None:
        """Delete a chunk by ID. Deleting a missing ID is a no-op."""
        ...
