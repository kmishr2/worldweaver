# WorldWeaver

WorldWeaver is an AI-assisted world-building app for writers, game masters, and creators. It helps users build fictional universes, remember established lore, generate canon-aware scenes, and detect contradictions before they become hard to fix.

The project is designed with two goals:

- Learn practical AI application development: RAG, embeddings, vector search, structured extraction, and agent-style workflows.
- Produce a resume-ready project with a clear product story and a demoable interface.

## Problem

Creative worlds become difficult to manage as they grow. A writer may define characters, locations, rules, factions, timelines, and events across many notes. Later, when writing a new scene, it is easy to forget a rule, contradict a character's history, or reuse inconsistent names.

WorldWeaver acts as a memory layer for a fictional universe.

## MVP

The first version focuses on a single-user local app with these features:

1. Create a world.
2. Add lore entries such as characters, places, factions, rules, events, and scenes.
3. Search lore semantically using embeddings and vector search.
4. Ask questions about the world with source-grounded answers.
5. Generate new scene ideas using retrieved canon.
6. Check proposed lore for possible contradictions.
7. Show citations for the lore used by each AI answer.

## What This Teaches

WorldWeaver is intentionally built around important AI engineering patterns:

- **Embeddings**: convert lore into vectors so related ideas can be found by meaning, not just keywords.
- **Vector database**: store and search lore chunks efficiently.
- **RAG**: retrieve relevant canon before generating answers.
- **Structured extraction**: turn free-form prose into entities like characters, locations, factions, and events.
- **Grounded generation**: generate scenes while referencing retrieved lore.
- **Contradiction checks**: compare new writing against existing canon.
- **Evaluation**: test whether retrieval and canon checks are working reliably.

## Tech Direction

The initial stack is:

- Frontend: Next.js + TypeScript
- Backend: FastAPI + Python
- App database: SQLite for the MVP
- Vector search: local Qdrant or Chroma
- AI provider: OpenAI-compatible chat and embedding models

This may change as the project evolves, but the architecture will stay centered on retrieval, citations, and structured lore memory.

## Project Layout

```text
worldweaver/
  frontend/          Next.js user interface
  backend/           FastAPI API and future AI workflows
  docs/              project scope, architecture, and learning notes
```

## Local Development

Install frontend dependencies:

```bash
cd frontend
npm install
npm run dev
```

The frontend calls the backend at `http://127.0.0.1:8000` by default. To use a different backend URL, set:

```bash
NEXT_PUBLIC_API_BASE_URL=http://127.0.0.1:8000
```

Install backend dependencies:

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Optional local LLM answers with Ollama:

```bash
cd backend
cp .env.example .env
```

The default `.env.example` uses Ollama:

```bash
LLM_PROVIDER=ollama
OLLAMA_BASE_URL=http://127.0.0.1:11434
OLLAMA_MODEL=llama3.1
EMBEDDING_PROVIDER=ollama
OLLAMA_EMBEDDING_MODEL=nomic-embed-text
```

Install Ollama, then pull the local generation and embedding models once:

```bash
ollama pull llama3.1
ollama pull nomic-embed-text
```

Make sure Ollama is running, then run the API:

```bash
.venv/bin/uvicorn app.main:app --log-level debug
```

If Ollama is not running, `/ask` still works using local fallback behavior. To use OpenAI for answer generation instead, set `LLM_PROVIDER=openai` and `OPENAI_API_KEY` in `.env`.

After changing `EMBEDDING_PROVIDER` or `OLLAMA_EMBEDDING_MODEL`, call `/worlds/{world_id}/reindex` so saved lore chunks are rebuilt with the current embedding model.

The backend starts with a simple health endpoint:

```bash
curl http://127.0.0.1:8000/health
```

## Build Plan

1. Product scope and architecture docs. Done.
2. App skeleton. Done.
3. Basic lore CRUD without AI. In progress.
4. Embeddings and vector search.
5. RAG question answering.
6. Structured lore extraction.
7. Canon contradiction checker.
8. Scene generator.
9. Demo world, README polish, and resume writeup.

## Current API Surface

The backend currently supports:

- `GET /health`
- `POST /worlds`
- `GET /worlds`
- `GET /worlds/{world_id}`
- `POST /worlds/{world_id}/lore-entries`
- `GET /worlds/{world_id}/lore-entries`
- `POST /worlds/{world_id}/reindex`
- `POST /worlds/{world_id}/search`
- `POST /worlds/{world_id}/ask`

The lore endpoints create the source-of-truth data that later AI features will retrieve from. Search can use local deterministic embeddings or Ollama embeddings, depending on `EMBEDDING_PROVIDER`.

The ask endpoint is the first RAG workflow. It retrieves relevant chunks and returns citations. With `LLM_PROVIDER=ollama`, it sends the retrieved lore to a local Ollama model. With `LLM_PROVIDER=openai`, it calls OpenAI's Responses API. If the configured model provider is unavailable, it falls back to a local formatter. With `EMBEDDING_PROVIDER=ollama`, retrieval vectors also come from a local Ollama embedding model.

The frontend currently provides a basic workspace for creating worlds and lore entries against those endpoints.

## Resume Pitch

Built WorldWeaver, an AI world-building system that uses RAG, vector search, structured lore extraction, and contradiction detection to generate canon-consistent fictional universes with cited source grounding.
