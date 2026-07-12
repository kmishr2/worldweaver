# WorldWeaver Backend

This FastAPI service will own the app data and AI workflows.

For the MVP it will handle:

- worlds
- lore entries
- lore chunks
- semantic search
- RAG answers
- canon checks
- scene generation

The backend currently exposes world, lore, search, reindex, and RAG question-answering endpoints.

## Development

Create a virtual environment and install dependencies:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Run the API:

```bash
uvicorn app.main:app --reload
```

Check:

```bash
curl http://127.0.0.1:8000/health
```

## Local LLM With Ollama

WorldWeaver can use Ollama for local answer generation and local embeddings.
The retrieval step still happens inside WorldWeaver: the backend searches saved
lore chunks first, then sends only the retrieved context to the local model.

Install Ollama, then pull the generation and embedding models once:

```bash
ollama pull llama3.1
ollama pull nomic-embed-text
```

Make sure Ollama is running:

```bash
ollama serve
```

Configure the backend:

```bash
cp .env.example .env
```

The default `.env.example` uses:

```bash
LLM_PROVIDER=ollama
OLLAMA_BASE_URL=http://127.0.0.1:11434
OLLAMA_MODEL=llama3.1
EMBEDDING_PROVIDER=ollama
OLLAMA_EMBEDDING_MODEL=nomic-embed-text
```

If Ollama is not running or the model is unavailable, `/ask` falls back to the
local formatter instead of failing the request.

After changing `EMBEDDING_PROVIDER` or `OLLAMA_EMBEDDING_MODEL`, reindex a world:

```bash
curl -X POST http://127.0.0.1:8000/worlds/1/reindex
```

Reindexing matters because vectors from different embedding models should not be
compared against each other.
