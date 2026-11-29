from pydantic import BaseModel, ConfigDict, Field

from procurement_assistant.rag.ingestion.models import DocumentMetadata


class RetrievedChunk(BaseModel):
    model_config = ConfigDict(extra="forbid")

    chunk_id: str
    text: str = Field(min_length=1)
    metadata: DocumentMetadata
    section: str | None = None
    chunk_index: int = Field(ge=0)
    score: float | None = None
    rank: int = Field(gt=0)