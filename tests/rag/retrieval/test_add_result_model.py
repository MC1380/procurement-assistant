import pytest
from pydantic import ValidationError

from procurement_assistant.rag.retrieval.models import AddResult


def test_add_result_accepts_valid_data():
    result = AddResult(
        added_chunk_ids=["chunk-1", "chunk-2"],
        duplicate_chunk_ids=["chunk-3"],
    )

    assert result.added_chunk_ids == ["chunk-1", "chunk-2"]
    assert result.duplicate_chunk_ids == ["chunk-3"]


def test_add_result_defaults_to_empty_lists():
    result = AddResult()

    assert result.added_chunk_ids == []
    assert result.duplicate_chunk_ids == []


def test_add_result_uses_independent_default_lists():
    first = AddResult()
    second = AddResult()

    first.added_chunk_ids.append("chunk-1")
    first.duplicate_chunk_ids.append("chunk-2")

    assert second.added_chunk_ids == []
    assert second.duplicate_chunk_ids == []


@pytest.mark.parametrize(
    "field",
    ["added_chunk_ids", "duplicate_chunk_ids"],
)
def test_add_result_rejects_invalid_field_types(field):
    with pytest.raises(ValidationError):
        AddResult(**{field: "chunk-1"})


def test_add_result_rejects_extra_fields():
    with pytest.raises(ValidationError):
        AddResult(
            added_chunk_ids=["chunk-1"],
            unknown_field="value",
        )
