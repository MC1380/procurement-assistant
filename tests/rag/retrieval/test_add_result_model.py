import pytest
from pydantic import ValidationError

from procurement_assistant.rag.retrieval.models import AddResult


def test_add_result_accepts_valid_data():
    result = AddResult(
        added_chunk_ids=["chunk-1"],
        batch_duplicate_chunk_ids=["chunk-2"],
        existing_chunk_ids=["chunk-3"],
    )

    assert result.added_chunk_ids == ["chunk-1"]
    assert result.batch_duplicate_chunk_ids == ["chunk-2"]
    assert result.existing_chunk_ids == ["chunk-3"]


def test_add_result_defaults_to_empty_lists():
    result = AddResult()

    assert result.added_chunk_ids == []
    assert result.batch_duplicate_chunk_ids == []
    assert result.existing_chunk_ids == []


def test_add_result_uses_independent_default_lists():
    first = AddResult()
    second = AddResult()

    first.added_chunk_ids.append("chunk-1")
    first.batch_duplicate_chunk_ids.append("chunk-2")
    first.existing_chunk_ids.append("chunk-3")

    assert second.added_chunk_ids == []
    assert second.batch_duplicate_chunk_ids == []
    assert second.existing_chunk_ids == []


@pytest.mark.parametrize(
    "field",
    [
        "added_chunk_ids",
        "batch_duplicate_chunk_ids",
        "existing_chunk_ids",
    ],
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
