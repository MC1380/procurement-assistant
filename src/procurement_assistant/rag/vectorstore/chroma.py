import chromadb

from procurement_assistant.rag.embeddings.models import EmbeddedChunk
from procurement_assistant.rag.ingestion.models import DocumentMetadata
from procurement_assistant.rag.retrieval.models import (
    AddResult,
    MetadataFilter,
    RetrievedChunk,
)


class ChromaVectorStore:
    """ChromaDB implementation of the VectorStore protocol."""

    def __init__(
        self,
        collection: chromadb.Collection,
    ) -> None:
        self._collection = collection

    def add(self, chunks: list[EmbeddedChunk]) -> AddResult:
        """Add unique chunks and report duplicate IDs by their source."""

        if not chunks:
            return AddResult()

        unique_chunks: list[EmbeddedChunk] = []
        batch_duplicate_ids: list[str] = []
        seen_ids: set[str] = set()
        reported_batch_duplicates: set[str] = set()

        # Keep the first occurrence of each chunk ID.
        for item in chunks:
            chunk_id = item.chunk.chunk_id

            if chunk_id in seen_ids:
                if chunk_id not in reported_batch_duplicates:
                    batch_duplicate_ids.append(chunk_id)
                    reported_batch_duplicates.add(chunk_id)
                continue

            seen_ids.add(chunk_id)
            unique_chunks.append(item)

        chunk_ids = [
            item.chunk.chunk_id
            for item in unique_chunks
        ]

        # Identify chunks that already exist in Chroma.
        existing = self._collection.get(ids=chunk_ids)
        existing_ids = set(existing["ids"])

        new_chunks = [
            item
            for item in unique_chunks
            if item.chunk.chunk_id not in existing_ids
        ]

        existing_chunk_ids = [
            item.chunk.chunk_id
            for item in unique_chunks
            if item.chunk.chunk_id in existing_ids
        ]

        # Add only chunks that do not already exist.
        if new_chunks:
            self._collection.add(
                ids=[
                    item.chunk.chunk_id
                    for item in new_chunks
                ],
                embeddings=[
                    item.embedding
                    for item in new_chunks
                ],
                documents=[
                    item.chunk.content
                    for item in new_chunks
                ],
                metadatas=[
                    {
                        **item.chunk.metadata.model_dump(exclude_none=True),
                        **(
                            {"section": item.chunk.section}
                            if item.chunk.section is not None
                            else {}
                        ),
                        "chunk_index": item.chunk.chunk_index,
                    }
                    for item in new_chunks
                ],
            )

        return AddResult(
            added_chunk_ids=[
                item.chunk.chunk_id
                for item in new_chunks
            ],
            batch_duplicate_chunk_ids=batch_duplicate_ids,
            existing_chunk_ids=existing_chunk_ids,
        )

    def _build_where_filter(
        self,
        filters: MetadataFilter | None,
    ) -> dict | None:
        if filters is None:
            return None

        conditions = filters.model_dump(exclude_none=True)

        if not conditions:
            return None

        if len(conditions) == 1:
            return conditions

        return {
            "$and": [
                {field: value}
                for field, value in conditions.items()
            ]
        }

    def search(
        self,
        query_embedding: list[float],
        k: int,
        filters: MetadataFilter | None = None,
    ) -> list[RetrievedChunk]:
        """Retrieve the most relevant chunks matching optional filters."""

        if k <= 0:
            raise ValueError("k must be greater than zero.")

        where_filter = self._build_where_filter(filters)

        query_args = {
            "query_embeddings": [query_embedding],
            "n_results": k,
            "include": ["documents", "metadatas", "distances"],
        }

        if where_filter is not None:
            query_args["where"] = where_filter

        results = self._collection.query(**query_args)

        ids = results["ids"][0]

        if not ids:
            return []

        documents = results["documents"][0]
        metadatas = results["metadatas"][0]
        distances = results["distances"][0]

        retrieved_chunks = []

        for rank, (chunk_id, text, raw_metadata, distance) in enumerate(
            zip(ids, documents, metadatas, distances, strict=True),
            start=1,
        ):
            metadata_data = dict(raw_metadata)

            section = metadata_data.pop("section", None)
            chunk_index = metadata_data.pop("chunk_index", None)

            metadata = DocumentMetadata.model_validate(metadata_data)

            retrieved_chunk = RetrievedChunk(
                chunk_id=chunk_id,
                text=text,
                metadata=metadata,
                section=section,
                chunk_index=chunk_index,
                score=distance,
                rank=rank,
            )

            retrieved_chunks.append(retrieved_chunk)

        return retrieved_chunks

    def delete(self, chunk_id: str) -> None:
        """Delete a chunk by ID. Deleting a missing ID is a no-op."""
        self._collection.delete(ids=[chunk_id])
