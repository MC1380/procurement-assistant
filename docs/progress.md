# ProcureFlow AI — Development Progress

> This file is a concise status snapshot. Code and test results are the source of truth. Do not mark a capability complete without implementation evidence and relevant verification.

## Current focus

Complete the end-to-end RAG application path by orchestrating document ingestion, embedding generation, vector indexing, and retrieval, then add repeatable retrieval evaluation.

## Implemented

### Procurement and conversation foundations

- LangGraph procurement workflow with deterministic business-rule checks and manager approval flow.
- Conversation graph with message processing and routes for information collection, cancellation, unrecognized input, inventory questions, and procurement handoff.
- Conversation state and routing modules.
- Conversation nodes for collecting information, handling cancellation and unrecognized input, and answering inventory questions.
- SQLite and SQLAlchemy persistence for simulated business data.

**Scope note:** The procurement-handoff route is currently a placeholder node. Do not describe the conversation graph as a complete end-to-end procurement experience.

### LLM integration and configuration

- LangChain-based chat-model integration and structured extraction with Pydantic.
- Centralized provider connection configuration.
- Separate embedding-model settings and factory, reusing provider connection settings without coupling embedding configuration to chat-specific settings.
- pytest test coverage for configuration and application components.

### RAG ingestion

- Markdown loading and YAML frontmatter parsing/validation.
- SHA-256 source-content hashing.
- Heading-aware document splitting and recursive token-aware chunking.
- Configurable chunk size and overlap (current baseline: 500 tokens and 75-token overlap).
- Synthetic category-level and product-specific knowledge documents.

### Embedding boundary

- Embedding model factory based on LangChain's `Embeddings` interface, with configurable model name and output dimensions.
- `EmbeddingService` exposing document and query embedding operations through dependency injection.
- Validation of expected embedding dimensions, document-vector count, and finite numeric values.
- `EmbeddedChunk` model pairing each source chunk with its embedding vector.
- `EmbeddingIndexingService` generating embeddings for chunk batches and preserving chunk/vector correspondence.
- Unit tests using fake/mock embedding implementations, including output-validation and indexing-coordination cases.

**Scope note:** Embeddings are generated and paired with chunks, but they are not yet persisted in a vector store.

### RAG retrieval contracts

- `RetrievedChunk` is owned by the retrieval package and reuses ingestion-layer `DocumentMetadata`.
- `MetadataFilter` defines optional filters for `category_key`, `sku`, and `product_model`; non-empty values are trimmed and validated.
- `AddResult` reports added IDs, duplicate IDs within the input batch, and IDs already present in the vector store separately.
- Unit tests cover the retrieval models, including validation, optional fields, and independent default result lists.

- Provider-independent `VectorStore` Protocol with `add`, `search`, and `delete` operations.
- ChromaDB adapter implementing add, duplicate detection/reporting, semantic search, metadata filtering, and delete.
- Unit tests using an autospecced Chroma collection mock and integration tests against an ephemeral ChromaDB client.

**Scope note:** The adapter receives a prepared collection through dependency injection. Persistent-client creation and lifecycle management are implemented in the application composition layer; end-to-end RAG orchestration is still incomplete.

### Persistent vector-store composition

- `create_chroma_vector_store` creates or retrieves the configured ChromaDB collection using an existing client and `VectorStoreSettings`.
- `open_vector_store` creates the configured persistent ChromaDB client, builds the adapter through the factory, and exposes it as the `VectorStore` Protocol.
- The composition context manager closes the client when the context exits, including when vector-store construction fails.
- Factory tests cover collection/adapter construction with a mock and real ChromaDB behavior with an ephemeral client.
- Composition tests cover dependency wiring and client cleanup on normal exit and construction failure.

**Scope note:** This completes persistent vector-store construction and lifecycle management only. It does not yet provide end-to-end ingestion, indexing, retrieval orchestration, or conversation integration.

### RAG evaluation foundation

- Retrieval evaluation dataset models and JSONL loading.
- Evidence normalization.
- Ground-truth evidence resolution from expected evidence to source chunks.
- Tests covering core evaluation utilities.

## In progress / not yet complete

- Orchestrate document ingestion, embedding generation, vector indexing, and retrieval end to end.
- Define safe document update/version replacement and index lifecycle behavior.
- Add retrieval metrics and a repeatable end-to-end evaluation runner.
- Define safe document update/version replacement and index lifecycle behavior.
- Integration of document retrieval into the LangGraph conversation workflow.
- Full end-to-end verification of conversation-to-procurement handoff.

## Planned sequence

1. Build the end-to-end indexing and retrieval workflow using the existing embedding, vector-store, and composition components.
2. Define safe document update/version replacement and index lifecycle behavior.
3. Build retrieval metrics and a repeatable evaluation runner.
4. Evaluate chunking and retrieval choices using the RAG evaluation dataset.
5. Connect database-backed inventory questions and document-grounded questions through explicit conversation routing.
6. Implement simulated procurement MCP server(s) and integrate an MCP client.
7. Expose application capabilities through FastAPI.
8. Build a Gradio demo.
9. Expand integration tests, observability, packaging, and deployment readiness.

Revisit this order only when a dependency or concrete requirement justifies it.

## Definition of done

A capability is complete only when:

- Its responsibility and boundaries are clear.
- Relevant automated tests exist and pass.
- External dependencies are isolated or mocked in unit tests.
- AI behavior has evaluation evidence where appropriate.
- Documentation reflects the actual implementation.
- Changes are committed with a meaningful message.

## Update protocol

At the end of each meaningful development session:

- Move work to **Implemented** only after checking the code and relevant test results.
- Keep incomplete or unverified work under **In progress / not yet complete**.
- Record material architectural decisions in [decisions.md](decisions.md).
- Include relevant test commands/results and commit references when they are known.
- Do not invent test results or treat this status file as more authoritative than the repository.
