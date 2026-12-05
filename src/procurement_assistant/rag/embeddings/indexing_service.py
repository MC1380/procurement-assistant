
from procurement_assistant.rag.embeddings.embedding_service import (
    EmbeddingService,
)
from procurement_assistant.rag.embeddings.models import EmbeddedChunk
from procurement_assistant.rag.ingestion.models import DocumentChunk


class EmbeddingIndexingService:
    """Coordinates embedding generation for document chunks."""

    def __init__(
        self,
        embedding_service: EmbeddingService,
    ) -> None:
        self._embedding_service = embedding_service

    def embed_chunks(
        self,
        chunks: list[DocumentChunk],
    ) -> list[EmbeddedChunk]:
        """Generate embeddings and associate them with their chunks."""

        if not chunks:
            raise ValueError("chunks cannot be empty.")

        texts = [chunk.content for chunk in chunks]

        embeddings = self._embedding_service.embed_documents(texts)

        return [
            EmbeddedChunk(
                chunk=chunk,
                embedding=embedding,
            )
            for chunk, embedding in zip(chunks, embeddings, strict=True)
        ]
