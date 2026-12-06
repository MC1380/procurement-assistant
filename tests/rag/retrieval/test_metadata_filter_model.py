import pytest
from pydantic import ValidationError

from procurement_assistant.rag.retrieval.models import MetadataFilter


def test_metadata_filter_accepts_all_fields():
    metadata_filter = MetadataFilter(
        category_key="motor",
        sku="MOTOR-001",
        product_model="SIM-IM-7K5-4P",
    )

    assert metadata_filter.category_key == "motor"
    assert metadata_filter.sku == "MOTOR-001"
    assert metadata_filter.product_model == "SIM-IM-7K5-4P"


@pytest.mark.parametrize(
    "filter_data",
    [
        {"category_key": "motor"},
        {"sku": "MOTOR-001"},
        {"product_model": "SIM-IM-7K5-4P"},
    ],
)
def test_metadata_filter_accepts_single_field(filter_data):
    metadata_filter = MetadataFilter(**filter_data)

    for field in ("category_key", "sku", "product_model"):
        expected = filter_data.get(field)
        assert getattr(metadata_filter, field) == expected


def test_metadata_filter_accepts_all_none_fields():
    metadata_filter = MetadataFilter()

    assert metadata_filter.category_key is None
    assert metadata_filter.sku is None
    assert metadata_filter.product_model is None


def test_metadata_filter_rejects_extra_fields():
    with pytest.raises(ValidationError):
        MetadataFilter(
            category_key="motor",
            unknown_field="value",
        )


@pytest.mark.parametrize(
    "field",
    ["category_key", "sku", "product_model"],
)
def test_metadata_filter_rejects_empty_strings(field):
    with pytest.raises(ValidationError):
        MetadataFilter(**{field: ""})


@pytest.mark.parametrize(
    "field",
    ["category_key", "sku", "product_model"],
)
def test_metadata_filter_rejects_invalid_types(field):
    with pytest.raises(ValidationError):
        MetadataFilter(**{field: 123})


@pytest.mark.parametrize(
    "filter_data",
    [
        {"category_key": "  "},
        {"sku": "   "},
        {"product_model": "    "},
    ],
)
def test_metadata_filter_rejects_whitespace_only_values(filter_data):
    with pytest.raises(ValidationError):
        MetadataFilter(**filter_data)


@pytest.mark.parametrize(
    "field",
    ["category_key", "sku", "product_model"],
)
def test_metadata_filter_strips_surrounding_whitespace(field):
    metadata_filter = MetadataFilter(**{field: "  motor  "})

    assert getattr(metadata_filter, field) == "motor"
