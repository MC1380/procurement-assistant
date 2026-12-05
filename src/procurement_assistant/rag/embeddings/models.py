from pydantic import BaseModel, ConfigDict, Field

from procurement_assistant.rag.ingestion.models import DocumentChunk


class EmbeddedChunk(BaseModel):
    """Represents a document chunk paired with its embedding vector."""

    model_config = ConfigDict(extra="forbid")

    chunk: DocumentChunk
    embedding: list[float] = Field(min_length=1)