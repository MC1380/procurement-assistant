import chromadb

from procurement_assistant.config.vectorstore import VectorStoreSettings
from procurement_assistant.rag.vectorstore.chroma import ChromaVectorStore


def create_chroma_vector_store(
    client: chromadb.ClientAPI,
    settings: VectorStoreSettings,
) -> ChromaVectorStore:
    """Create a ChromaVectorStore using an existing Chroma client."""

    collection = client.get_or_create_collection(
        name=settings.collection_name,
        configuration={
            "hnsw": {
                "space": settings.distance_metric,
            }
        },
    )

    return ChromaVectorStore(collection=collection)
