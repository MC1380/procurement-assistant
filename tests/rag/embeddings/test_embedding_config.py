from types import SimpleNamespace
from unittest.mock import Mock

from pydantic import SecretStr

import procurement_assistant.config.embeddings as embedding_config

from procurement_assistant.config.embeddings import (
    EmbeddingSettings,
    get_embedding_settings,
)


def test_embedding_settings_uses_default_model():
    settings = EmbeddingSettings(_env_file=None)

    assert settings.model == "text-embedding-3-small"


def test_embedding_settings_reads_environment_variable(monkeypatch):
    monkeypatch.setenv("EMBEDDING_MODEL", "custom-embedding-model")

    settings = EmbeddingSettings(_env_file=None)

    assert settings.model == "custom-embedding-model"


def test_get_embedding_settings_returns_cached_instance():
    get_embedding_settings.cache_clear()

    first = get_embedding_settings()
    second = get_embedding_settings()

    assert first is second

    get_embedding_settings.cache_clear()


def test_embedding_settings_uses_default_dimensions():
    settings = EmbeddingSettings(_env_file=None)

    assert settings.dimensions == 1536


def test_embedding_settings_reads_dimensions_from_environment(monkeypatch):
    monkeypatch.setenv("EMBEDDING_DIMENSIONS", "3072")

    settings = EmbeddingSettings(_env_file=None)

    assert settings.dimensions == 3072


def test_get_embedding_model_passes_dimensions_to_provider(monkeypatch):
    settings = EmbeddingSettings(
        model="text-embedding-3-small",
        dimensions=3072,
        _env_file=None,
    )

    openai_settings = SimpleNamespace(
        api_key=SecretStr("test-api-key"),
        base_url="https://example.com",
    )

    embedding_model = Mock()

    provider_factory = Mock(return_value=embedding_model)

    monkeypatch.setattr(
        embedding_config,
        "get_embedding_settings",
        lambda: settings,
    )
    monkeypatch.setattr(
        embedding_config,
        "get_openai_settings",
        lambda: openai_settings,
    )
    monkeypatch.setattr(
        embedding_config,
        "OpenAIEmbeddings",
        provider_factory,
    )

    result = embedding_config.get_embedding_model()

    assert result is embedding_model

    provider_factory.assert_called_once_with(
        model="text-embedding-3-small",
        dimensions=3072,
        api_key="test-api-key",
        base_url="https://example.com",
    )