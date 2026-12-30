# ProcureFlow AI — Architecture Decision Log

This log records durable decisions that affect system boundaries, dependencies, safety, or long-term maintainability. Add a dated decision when a new choice materially affects the architecture.

## ADR-001 — Deterministic business rules remain authoritative

**Status:** Accepted

**Decision**

Inventory, supplier eligibility, budget, procurement policy, and approval rules are enforced by deterministic application logic. The LLM may interpret user intent and help gather information, but it cannot approve a purchase or override business constraints.

**Rationale**

LLM output is probabilistic. Business constraints and authorization decisions must be explicit, testable, and predictable.

**Consequences**

- Keep business rules outside prompts and model-generated decisions.
- Validate tool inputs and outputs.
- Test rule boundaries independently from LLM behavior.
- Require appropriate human approval for sensitive operations.

## ADR-002 — Conversation collection and procurement execution are separate responsibilities

**Status:** Accepted

**Decision**

The conversation workflow gathers and clarifies request information; the procurement workflow evaluates a sufficiently complete request against business rules and approval requirements.

**Rationale**

Separating interaction management from business execution reduces coupling and makes both workflows easier to test and evolve.

**Consequences**

- Keep conversation state and procurement decision state conceptually distinct.
- Pass validated structured request data between workflows.
- A request being ready for review does not imply approval or execution.

## ADR-003 — SQLite is the initial business-data store

**Status:** Accepted for current project scope

**Decision**

Use SQLite with SQLAlchemy for the initial simulated procurement database.

**Rationale**

SQLite is sufficient for the current local educational and portfolio scope, keeps development simple, and allows focus on agent behavior and software architecture.

**Consequences**

- Keep persistence access behind clear application boundaries.
- Avoid introducing a production database before concurrency or deployment requirements justify it.
- Reassess if multi-user deployment or operational constraints require a different database.

## ADR-004 — External procurement operations remain simulated

**Status:** Accepted

**Decision**

The project does not create real purchase orders, payments, or supplier transactions. External systems and integrations are simulated.

**Rationale**

Simulation enables realistic workflow design without real-world financial or operational effects.

**Consequences**

- Make simulation boundaries explicit in tool descriptions and documentation.
- Do not expose real transaction credentials or endpoints.
- Preserve approval and permission checks in the simulated workflow.

## ADR-005 — Structured business facts and document knowledge use different retrieval paths

**Status:** Accepted

**Decision**

Relational database queries remain the source for structured operational facts such as inventory. RAG is used for unstructured technical and policy documents.

**Rationale**

Vector search is not a substitute for exact queries over structured business data. Separating the paths improves correctness and makes retrieval behavior easier to evaluate.

**Consequences**

- Route inventory questions to the database.
- Route document-grounded technical questions to RAG.
- Combine both paths only when a question genuinely requires both.
- Do not infer product-specific specifications from generic category documents.

## ADR-006 — Add infrastructure only when a concrete requirement justifies it

**Status:** Accepted

**Decision**

Introduce technologies such as ChromaDB, MCP, FastAPI, Gradio, Redis, PostgreSQL, and deployment infrastructure incrementally, when the next project capability needs them.

**Rationale**

A portfolio project should demonstrate sound engineering decisions, not the number of frameworks in its dependency list.

**Consequences**

- Explain the problem and trade-offs before adding a dependency.
- Prefer the simplest design that meets current requirements.
- Revisit decisions when scale, reliability, security, or deployment requirements change.

## ADR-007 — Separate provider connection settings from embedding-model settings

**Date:** 2026-11-28

**Status:** Accepted

**Decision**

Keep shared provider connection settings (such as API credentials and base URL) separate from embedding-specific model settings. The embedding-model factory composes these settings when constructing the provider implementation.

**Rationale**

Provider connectivity and model selection are different configuration responsibilities. Separating them avoids coupling embedding configuration to chat-model concerns while still allowing connection details to be reused.

**Consequences**

- Keep provider credentials in centralized secret-aware configuration.
- Keep embedding model selection under embedding-specific settings.
- Inject the LangChain `Embeddings` interface into `EmbeddingService` rather than constructing a provider inside the service.
- Test service behavior with fake or mocked embeddings so unit tests do not require a live provider.


## ADR-008 — Retrieved chunks belong to the retrieval layer

**Date:** 2026-11-29

**Status:** Accepted

**Context**

A retrieved chunk is the result produced by a retrieval operation. Evaluation consumes these results, but retrieval results are also needed by other application components and should not be owned by the evaluation package.

**Decision**

Define `RetrievedChunk` in the `rag/retrieval` package. Reuse the ingestion-layer `DocumentMetadata` model rather than duplicating document metadata fields. Include chunk identity, text, metadata, section, chunk index, optional score, and rank.

**Alternatives**

- Keep `RetrievedChunk` in the evaluation package, which would make a core retrieval result depend conceptually on its downstream evaluator.
- Duplicate document metadata fields in the retrieval model, which would create multiple representations of the same metadata contract.

**Consequences**

- Retrieval owns the representation of retrieved results; evaluation consumes it.
- Metadata remains consistent with the ingestion model.
- The score is optional because some retrieval implementations may not expose one.
- Score semantics may vary by vector-store implementation (for example, similarity versus distance); consumers must not assume a universal range or interpretation.
- Section and chunk index preserve traceability for debugging and retrieval evaluation.

## ADR-009 — Inject expected embedding dimensions into EmbeddingService

**Date:** 2026-11-29

**Status:** Accepted

**Context**

The embedding service needs to validate provider outputs against the dimensionality expected by the application. Making the service depend on the complete configuration model would couple the RAG service layer to the configuration package.

**Decision**

Inject the expected dimension count into `EmbeddingService` as a scalar constructor argument (`expected_dimensions`) rather than injecting the complete `EmbeddingSettings` object. The service validates every generated vector against this expected dimension count.

**Alternatives**

- Inject the complete `EmbeddingSettings` model, which gives the service access to unrelated configuration and couples it to that model.
- Read configuration directly inside `EmbeddingService`, which hides a dependency and makes isolated testing harder.

**Consequences**

- The composition/factory layer maps `EmbeddingSettings.dimensions` to the service constructor.
- `EmbeddingService` remains independent of the configuration package.
- Unit tests can inject a small expected dimension value without loading environment configuration.
- The service validates document output count, vector dimensions, and finite numeric values, as well as query-vector dimensions and values.

## ADR-010 — Separate embedding generation from chunk-indexing coordination

**Date:** 2026-12-06

**Status:** Accepted

**Context**

Embedding generation and preparing document chunks for indexing are related but distinct responsibilities. The embedding provider should not need to know about ingestion-layer chunk models or how vectors are paired with source chunks.

**Decision**

Keep `EmbeddingService` responsible for generating and validating embedding vectors. Keep `EmbeddingIndexingService` responsible for extracting text from `DocumentChunk` objects, calling the embedding service in a batch, and pairing each chunk with its corresponding vector as an `EmbeddedChunk`.

**Alternatives**

- Move chunk extraction and pairing into `EmbeddingService`, which would couple a general embedding boundary to ingestion models and indexing workflow details.
- Combine both responsibilities in a single service, which would make provider integration and chunk-indexing coordination harder to change and test independently.

**Consequences**

- `EmbeddingService` remains reusable for both document and query embeddings.
- `EmbeddingIndexingService` depends on the embedding service contract, not on a specific provider implementation.
- Chunk/vector count mismatches fail rather than silently misaligning source chunks and vectors.
- Persistent storage remains a separate responsibility to be designed at the vector-store boundary.

## Decision record template

For future decisions, record:

- **ADR number and title**
- **Date**
- **Status:** Proposed, Accepted, Superseded, or Rejected
- **Context:** The problem and constraints
- **Decision:** What was selected
- **Alternatives:** Relevant options considered
- **Consequences:** Benefits, costs, and follow-up work

## ADR-011 — Define explicit retrieval request and add-result models

**Date:** 2026-12-06

**Status:** Accepted

**Context**

The vector-store boundary needs stable, validated data contracts shared by different adapters and application services. Retrieval results should be owned by the retrieval layer, and search filters should express only supported metadata criteria. Adding chunks also needs to report distinct duplicate outcomes in a structured way.

**Decision**

Define the following Pydantic models in `rag/retrieval/models.py`:

- `RetrievedChunk` represents a returned chunk and reuses ingestion-layer `DocumentMetadata`.
- `MetadataFilter` contains optional `category_key`, `sku`, and `product_model` criteria. Non-null values are stripped and must contain at least one non-whitespace character. Unknown fields are rejected.
- `AddResult` contains `added_chunk_ids`, `batch_duplicate_chunk_ids`, and `existing_chunk_ids`, each defaulting to an independent empty list.

**Alternatives**

- Return a free-form status/message string, which is harder for callers to inspect and branch on reliably.
- Combine all duplicate cases into one list, which loses the distinction between repeated IDs in the submitted batch and records already stored.
- Place search filters in ingestion metadata, which would conflate source-document description with caller-supplied search criteria.

**Consequences**

- Retrieval contracts are defined independently of a specific vector-store implementation.
- Callers can distinguish newly added chunks, duplicate IDs within the current batch, and IDs already present in storage.
- Filter validation is centralized and testable.
- These models define data contracts only; backend behavior and infrastructure failures remain the responsibility of the concrete adapter.


## ADR-012 — Use ChromaDB for the initial vector-store adapter

**Date:** 2026-12-07

**Status:** Accepted

**Context**

The RAG implementation needs a vector store that supports semantic search, persistence, and metadata filtering. The immediate project milestone is a reliable local demo. At this stage, simple local development and operation are more valuable than optimizing for production-scale deployment before workload and operational requirements are known.

The application has already defined a provider-independent `VectorStore` Protocol. This creates an application-facing contract for adding embedded chunks, searching with optional metadata filters, and deleting chunks.

**Decision**

Use ChromaDB as the first concrete vector-store implementation behind the `VectorStore` Protocol. Start with a local persistent configuration suitable for development and the demo. Implement only this adapter initially; do not add a second vector-store backend without a concrete requirement.

Keep Qdrant as a possible future alternative. Reassess the choice when production deployment, scale, concurrency, availability, or operational requirements become concrete.

**Alternatives**

- **Qdrant:** A capable alternative with local and server deployment modes. It remains a candidate if future deployment or operational needs justify it.
- **FAISS:** A vector similarity-search library, but not a complete vector database for this application's needs. Metadata management and parts of the persistence and storage lifecycle would require additional application code.
- **Implement multiple adapters now:** Rejected because maintaining and testing multiple backends before there is a real use case would add complexity without improving the current demo.

**Rationale**

- ChromaDB provides a straightforward path for local development and persistent vector storage.
- Its vector-search and metadata-filtering capabilities align with the initial RAG requirements.
- Implementing one adapter keeps the current scope focused and avoids premature infrastructure work.
- The Protocol keeps application services dependent on an application-owned abstraction rather than ChromaDB-specific APIs.

**Consequences**

- ChromaDB-specific code must remain inside its adapter and composition/configuration boundary.
- The adapter must translate the application's `MetadataFilter` and retrieval contracts into ChromaDB operations.
- The adapter must preserve the agreed application semantics for duplicate handling, deletion, and partial outcomes on infrastructure failure.
- The `VectorStore` Protocol reduces coupling, but does not guarantee a zero-change migration. A future adapter must preserve the contract's behavior, and shared contract tests should be used to verify compatibility.
- Retrieval scores may have backend-specific semantics; consumers must not assume a universal score range or interpretation.
- Production suitability must be evaluated separately rather than inferred from successful local execution.

**Security considerations**

- The latest release found during the decision review is ChromaDB 1.5.9. Public advisories list this release as affected by issues in Chroma's HTTP server endpoints and authorization components; the reviewed advisories do not list a patched release at the time of this decision.
- The initial implementation must use the embedded `PersistentClient` only. Do not start or expose a Chroma HTTP server as part of this phase.
- Do not enable or pass `trust_remote_code` or configure untrusted remote embedding/model repositories.
- This deployment choice reduces exposure to the reported server-endpoint attack paths; it is not a claim that the dependency is vulnerability-free.
- Before any server deployment, re-check the advisories and require a patched release or a documented security review and mitigation plan.

## ADR-013 — Implement the ChromaDB adapter behind the VectorStore protocol

**Date:** 2026-12-26

**Status:** Accepted

**Context**

The project has a provider-independent `VectorStore` Protocol and retrieval data contracts. The RAG subsystem needs a concrete adapter to persist embedded chunks, retrieve semantically relevant chunks with metadata filters, and delete indexed chunks. The immediate scope is a locally testable adapter; application startup/composition and persistent deployment wiring are separate concerns.

**Decision**

Implement `ChromaVectorStore` in `rag/vectorstore/chroma.py` as an implementation of the application-owned `VectorStore` Protocol. Inject a prepared `chromadb.Collection` into its constructor rather than creating a Chroma client inside the adapter.

The adapter provides:

- Batch addition that keeps the first occurrence of each ID in the submitted batch, reports repeated batch IDs separately, checks which IDs already exist, and does not overwrite existing records.
- Semantic search that translates `MetadataFilter` to Chroma metadata filters with AND semantics and maps returned documents, metadata, distances, and ordering into validated `RetrievedChunk` models.
- Deletion by chunk ID; deleting a missing ID is a no-op.

**Alternatives**

- Construct the Chroma client and collection inside the adapter, which would hide infrastructure construction and make dependency injection and isolated tests harder.
- Couple application services directly to ChromaDB APIs, which would leak backend-specific types and operations across the vector-store boundary.
- Add multiple vector-store implementations now, which would increase maintenance and test scope without a current requirement.

**Consequences**

- The adapter depends on ChromaDB, while application-facing consumers should depend on the `VectorStore` Protocol.
- The outer composition/configuration layer is responsible for creating the client and selecting the collection. The current adapter tests use ChromaDB's ephemeral client; persistent-client application wiring remains future work.
- Unit tests use an autospecced collection mock, while integration tests exercise actual ChromaDB collection behavior.
- Chroma distance values are exposed through the generic `score` field without normalization. Their semantics are backend-specific.
- The adapter's add operation performs an existence lookup before insertion. Concurrent writers may still race between lookup and add; stronger atomic upsert or conflict handling must be designed if concurrent indexing becomes a requirement.
- Successful adapter tests do not establish production readiness, document lifecycle safety, or end-to-end RAG integration.

## ADR-014 — Manage persistent vector-store construction in the composition layer

**Date:** 2026-12-30

**Status:** Accepted

**Context**

The ChromaDB adapter implements the application-owned `VectorStore` Protocol and receives a prepared `chromadb.Collection` through constructor injection. The application still needs a clear place to create the persistent ChromaDB client, select or create the configured collection, assemble the adapter, and manage the client's resource lifecycle.

Putting client construction inside the adapter would couple adapter behavior to application configuration and resource ownership. Making application services construct the client would spread infrastructure details into consumers that should depend only on the vector-store contract.

**Decision**

Separate vector-store construction into two infrastructure boundaries:

- `rag/vectorstore/factory.py` provides `create_chroma_vector_store(client, settings)`. It uses the supplied client and `VectorStoreSettings` to create or retrieve the configured collection, then returns a `ChromaVectorStore`. The factory does not create or close the client.
- `composition.py` provides `open_vector_store(settings)`. It creates a ChromaDB `PersistentClient`, delegates collection and adapter construction to the factory, yields the resulting object through the `VectorStore` Protocol, and closes the client when the context exits.

Application-facing consumers should receive the `VectorStore` dependency rather than construct ChromaDB clients or collections themselves.

**Alternatives**

- Construct the ChromaDB client inside `ChromaVectorStore`, which would mix adapter operations with infrastructure setup and lifecycle management.
- Let each application service create its own client, which would duplicate setup and leak backend-specific concerns into service code.
- Introduce a general-purpose dependency-injection container, which is unnecessary while the current composition has a small and explicit lifecycle boundary.

**Consequences**

- Client lifecycle ownership is explicit: the composition context manager owns and closes the client; consumers use the yielded vector store within the context's lifetime.
- The factory can be tested independently with a mocked client and with ChromaDB's ephemeral client.
- Composition tests verify dependency wiring and cleanup both after normal context exit and when vector-store construction fails.
- Application services can remain dependent on the `VectorStore` Protocol, supporting substitution of another adapter if it preserves the contract's behavior and semantics.
- Consumers must not retain the yielded vector store beyond the context-manager scope because its underlying client is closed on exit.
- This decision establishes persistent vector-store construction and lifecycle management; it does not claim that end-to-end RAG ingestion, indexing, retrieval, or conversation integration is complete.

