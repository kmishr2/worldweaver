# Architecture

## High-Level Shape

WorldWeaver is split into four layers:

1. User interface
2. API/backend
3. storage layer
4. AI layer

The important design principle is separation: normal app behavior should work without AI first. AI features are then added on top of reliable data storage and retrieval.

## Proposed Stack

### Frontend

- Next.js
- TypeScript
- React
- A focused UI for worlds, lore entries, chat, and canon checks

### Backend

- FastAPI
- Python
- REST endpoints for app actions
- AI orchestration code for retrieval, generation, extraction, and checks

### App Database

- SQLite for the MVP

SQLite is enough for local development and keeps the first version simple. If the project later needs auth, multi-user support, or deployment at scale, Postgres is the natural upgrade.

### Vector Store

Initial options:

- Chroma for simplest local setup
- Qdrant for a more production-like vector database

The vector store contains embeddings for lore chunks and possibly extracted entities.

## Core Data Flow

### Adding Lore

1. User creates or edits a lore entry.
2. Backend stores the raw lore entry in SQLite.
3. Backend chunks the text.
4. Backend creates embeddings for each chunk using the configured embedding provider.
5. Backend stores chunk vectors, embedding provider, and embedding model in SQLite as a temporary local vector store.
6. Optional later step: AI extracts structured entities and relationships.

### Asking A Question

1. User asks a question about a world.
2. Backend embeds the question using the configured embedding provider.
3. Local vector search retrieves relevant lore chunks.
4. Backend builds citations from retrieved chunks.
5. If `LLM_PROVIDER=ollama`, Backend sends the question and retrieved context to the local Ollama server.
6. If `LLM_PROVIDER=openai`, Backend sends the question and retrieved context to OpenAI's Responses API.
7. If the configured model provider is unavailable, Backend uses a local fallback formatter.
8. Backend returns answer, citations, answer source, and retrieval metadata.

### Checking Canon

1. User submits a draft scene or new lore.
2. Backend retrieves relevant existing lore.
3. LLM compares the draft against retrieved canon.
4. Backend returns possible contradictions with severity and citations.

### Generating A Scene

1. User provides a creative prompt.
2. Backend retrieves relevant canon.
3. LLM generates a scene or outline.
4. LLM cites the lore it used.
5. Backend returns the generated text and source references.

## Initial Data Model

### World

- id
- name
- genre
- premise
- tone
- created_at
- updated_at

### LoreEntry

- id
- world_id
- title
- type
- body
- tags
- importance
- status
- created_at
- updated_at

### LoreChunk

- id
- world_id
- lore_entry_id
- chunk_index
- text
- token_count
- embedding
- created_at

### Entity

- id
- world_id
- name
- type
- description
- source_lore_entry_id
- created_at

### Relationship

- id
- world_id
- source_entity_id
- target_entity_id
- relationship_type
- description
- source_lore_entry_id

## AI Concepts Mapped To Product Features

| Product feature | AI concept |
| --- | --- |
| Semantic lore search | embeddings and vector search |
| Cited Q&A | RAG |
| Scene generation | grounded generation |
| Entity extraction | structured outputs |
| Canon checker | retrieval + reasoning |
| Related lore suggestions | similarity search |
| Demo evaluation set | AI evaluation |

## Design Choices

### Why store raw lore in SQLite?

The vector database is for semantic search, not as the source of truth. SQLite keeps the canonical app data simple, inspectable, and easy to back up.

### Why use chunks?

Long lore entries may contain multiple concepts. Chunking allows retrieval to find the relevant section instead of returning a whole long entry every time.

### Why citations?

Citations make the AI behavior explainable. They also make the project more credible in a resume or interview because the app is not just generating text blindly.

### Why start without agents?

The first AI milestone should be a simple RAG pipeline. Once retrieval and citations work, agent-style workflows can be added for multi-step tasks like "extract entities, update graph, then check contradictions."

## First Implementation Milestone

The first coding milestone created:

- a frontend shell
- a backend shell
- SQLite persistence for worlds and lore entries
- basic create/read flows

No AI was added in this milestone. This keeps the foundation easy to debug.

## Current Backend Modules

- `app/main.py`: FastAPI app, route definitions, startup setup.
- `app/database.py`: SQLite connection and table creation.
- `app/schemas.py`: Pydantic request and response models.
- `app/repositories.py`: database operations for worlds and lore entries.
- `app/text_processing.py`: chunking, local hash embeddings, and vector similarity.
- `app/embeddings.py`: provider-based embedding generation through local hash vectors or Ollama.
- `app/answering.py`: RAG orchestration for question answering.
- `app/llm.py`: optional Ollama and OpenAI generation clients.

This separation matters because AI workflows will later call the same repository functions when they need saved lore.

## Current Retrieval Approach

WorldWeaver can use either a simple local embedding implementation or Ollama embeddings. The local implementation hashes tokens into a fixed-size vector and compares vectors with cosine similarity.

The local hash version is not as semantically powerful as a real embedding model. It is intentionally simple so the project can teach the retrieval pipeline first:

1. chunk source text
2. embed each chunk
3. store vectors
4. embed the query
5. compare vectors
6. return the most relevant chunks

With `EMBEDDING_PROVIDER=ollama`, WorldWeaver sends text to Ollama's local embedding endpoint and stores the returned vector with the chunk. Chunks also store `embedding_provider` and `embedding_model`, so search only compares vectors from the same vector space.

## Current Ask Flow

`POST /worlds/{world_id}/ask` is the first RAG-shaped endpoint:

1. receive a question
2. retrieve relevant lore chunks
3. create citations from the retrieved chunks
4. generate an answer with Ollama or OpenAI if configured
5. otherwise return a local fallback answer

The endpoint remains testable without network calls because the local fallback path is always available.

## Local LLM Provider

WorldWeaver uses `LLM_PROVIDER` to decide which generator handles retrieved context:

- `ollama`: call a local Ollama model, currently defaulting to `llama3.1`.
- `openai`: call OpenAI's Responses API.
- `local`: skip LLM calls and use the deterministic fallback formatter.

This provider switch is intentionally small. The RAG pipeline stays the same:
retrieve saved lore first, build citations, then ask the selected model to answer
only from that retrieved context.

WorldWeaver uses `EMBEDDING_PROVIDER` to decide how retrieval vectors are created:

- `ollama`: call a local Ollama embedding model, currently defaulting to `nomic-embed-text`.
- `local`: use the deterministic local hash embedding function.

After changing embedding providers or models, existing lore should be reindexed
so stored chunk vectors and query vectors come from the same model.
