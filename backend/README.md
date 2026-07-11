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

The first version only exposes a health endpoint. That is intentional: we want a small working backend before adding data models and AI.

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

