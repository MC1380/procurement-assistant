from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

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


NonEmptyString = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1),
]


class MetadataFilter(BaseModel):
    model_config = ConfigDict(extra="forbid")

    category_key: NonEmptyString | None = None
    sku: NonEmptyString | None = None
    product_model: NonEmptyString | None = None


class AddResult(BaseModel):
    model_config = ConfigDict(extra="forbid")

    added_chunk_ids: list[str] = Field(default_factory=list)
    batch_duplicate_chunk_ids: list[str] = Field(default_factory=list)
    existing_chunk_ids: list[str] = Field(default_factory=list)
