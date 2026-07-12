from app.embeddings import create_embedding, create_ollama_embedding


class FakeEmbeddingResponse:
    def raise_for_status(self) -> None:
        return None

    def json(self) -> dict[str, list[list[float]]]:
        return {"embeddings": [[0.1, 0.2, 0.3]]}


def test_create_ollama_embedding_calls_local_embed_endpoint(monkeypatch) -> None:
    captured_payload = {}

    def fake_post(url, json, timeout):
        captured_payload["url"] = url
        captured_payload["json"] = json
        captured_payload["timeout"] = timeout
        return FakeEmbeddingResponse()

    monkeypatch.setenv("OLLAMA_BASE_URL", "http://127.0.0.1:11434")
    monkeypatch.setenv("OLLAMA_EMBEDDING_MODEL", "nomic-embed-text")
    monkeypatch.setattr("app.embeddings.httpx.post", fake_post)

    embedding = create_ollama_embedding("Mira Valen is heir to the Moon Throne.")

    assert embedding is not None
    assert embedding.vector == [0.1, 0.2, 0.3]
    assert embedding.provider == "ollama"
    assert embedding.model == "nomic-embed-text"
    assert captured_payload["url"] == "http://127.0.0.1:11434/api/embed"
    assert captured_payload["json"] == {
        "model": "nomic-embed-text",
        "input": "Mira Valen is heir to the Moon Throne.",
    }
    assert captured_payload["timeout"] == 30.0


def test_create_embedding_falls_back_when_ollama_is_unavailable(monkeypatch) -> None:
    def fake_create_ollama_embedding(text):
        assert text == "missing local model"
        return None

    monkeypatch.setenv("EMBEDDING_PROVIDER", "ollama")
    monkeypatch.setattr(
        "app.embeddings.create_ollama_embedding",
        fake_create_ollama_embedding,
    )

    embedding = create_embedding("missing local model")

    assert embedding.provider == "local_fallback"
    assert embedding.model == "local-hash-v1"
    assert len(embedding.vector) == 64
