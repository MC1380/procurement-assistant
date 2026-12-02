import math

from langchain_core.embeddings import Embeddings


class EmbeddingService:
    """Provides validated embedding operations."""

    def __init__(
        self,
        model: Embeddings,
        expected_dimensions: int,
    ) -> None:
        if expected_dimensions <= 0:
            raise ValueError(
                "expected_dimensions must be greater than zero."
            )

        self._model = model
        self._expected_dimensions = expected_dimensions

    def _validate_vector(
        self,
        vector: list[float],
        index: int | None = None,
    ) -> None:
        """Validate embedding vector dimensions and values."""

        location = (
            f" at index {index}"
            if index is not None
            else ""
        )

        if len(vector) != self._expected_dimensions:
            raise ValueError(
                f"Invalid embedding dimensions{location}: "
                f"expected {self._expected_dimensions}, "
                f"received {len(vector)}."
            )

        if not all(math.isfinite(value) for value in vector):
            raise ValueError(
                f"Embedding vector{location} "
                "contains non-finite values."
            )

    def embed_documents(
        self,
        texts: list[str],
    ) -> list[list[float]]:
        """Generate and validate embeddings for multiple documents."""

        vectors = self._model.embed_documents(texts)

        if len(vectors) != len(texts):
            raise ValueError(
                "Invalid number of embedding vectors: "
                f"expected {len(texts)}, "
                f"received {len(vectors)}."
            )

        for index, vector in enumerate(vectors):
            self._validate_vector(vector, index)

        return vectors

    def embed_query(
        self,
        text: str,
    ) -> list[float]:
        """Generate and validate an embedding for a query."""

        vector = self._model.embed_query(text)

        self._validate_vector(vector)

        return vector
