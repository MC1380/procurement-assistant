from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import field_validator
from pathlib import Path

from procurement_assistant.config.paths import PROJECT_ROOT

class VectorStoreSettings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_prefix="VECTORSTORE_",
        env_file_encoding="utf-8",
        extra="ignore",
    )


    collection_name: str = "procurement_knowledge"
    persist_directory: Path = PROJECT_ROOT / "data" / "chromadb"
    distance_metric: Literal["l2", "cosine", "ip"] = "l2"

    @field_validator("persist_directory")
    @classmethod
    def resolve_persist_directory(cls, value: Path) -> Path:
        if not value.is_absolute():
            value = PROJECT_ROOT / value
        return value.resolve()
