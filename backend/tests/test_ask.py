from fastapi.testclient import TestClient

from app.llm import GeneratedAnswer
from app.main import app


def _create_world_with_lore(client: TestClient) -> int:
    world_response = client.post(
        "/worlds",
        json={
            "name": "The Moonsteel Kingdoms",
            "genre": "Fantasy",
            "premise": "A realm ruled by lunar succession.",
            "tone": "mythic",
        },
    )
    world_id = world_response.json()["id"]

    client.post(
        f"/worlds/{world_id}/lore-entries",
        json={
            "title": "Mira Valen",
            "type": "character",
            "body": "Mira Valen is heir to the Moon Throne and carries a moonsteel oath.",
            "tags": ["royalty"],
            "importance": 5,
            "status": "canon",
        },
    )

    return world_id


def test_ask_returns_local_fallback_answer_with_citations(monkeypatch) -> None:
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.setenv("LLM_PROVIDER", "local")

    with TestClient(app) as client:
        world_id = _create_world_with_lore(client)
        response = client.post(
            f"/worlds/{world_id}/ask",
            json={"question": "Who is heir to the moon throne?", "limit": 3},
        )

    assert response.status_code == 200
    body = response.json()
    assert "Mira Valen" in body["answer"]
    assert body["retrieval_count"] == 1
    assert body["answer_source"] == "local_fallback"
    assert body["model"] is None
    assert body["citations"][0]["lore_entry_title"] == "Mira Valen"


def test_ask_handles_no_relevant_lore() -> None:
    with TestClient(app) as client:
        world_response = client.post(
            "/worlds",
            json={
                "name": "Empty World",
                "genre": "Fantasy",
                "premise": "",
                "tone": "",
            },
        )
        world_id = world_response.json()["id"]
        response = client.post(
            f"/worlds/{world_id}/ask",
            json={"question": "Who rules the western sea?"},
        )

    assert response.status_code == 200
    body = response.json()
    assert body["citations"] == []
    assert body["retrieval_count"] == 0
    assert body["answer_source"] == "local"
    assert "could not find relevant saved lore" in body["answer"]


def test_ask_requires_existing_world() -> None:
    with TestClient(app) as client:
        response = client.post(
            "/worlds/999/ask",
            json={"question": "Who is Mira?"},
        )

    assert response.status_code == 404
    assert response.json()["detail"] == "World not found"


def test_ask_uses_llm_answer_when_available(monkeypatch) -> None:
    def fake_generate_llm_answer(question, citations):
        assert question == "Who is heir to the moon throne?"
        assert citations[0].lore_entry_title == "Mira Valen"
        return GeneratedAnswer(
            text="Mira Valen is the heir to the Moon Throne.",
            model="test-model",
            provider="ollama",
        )

    monkeypatch.setattr(
        "app.answering.generate_llm_answer",
        fake_generate_llm_answer,
    )

    with TestClient(app) as client:
        world_id = _create_world_with_lore(client)
        response = client.post(
            f"/worlds/{world_id}/ask",
            json={"question": "Who is heir to the moon throne?", "limit": 3},
        )

    assert response.status_code == 200
    body = response.json()
    assert body["answer"] == "Mira Valen is the heir to the Moon Throne."
    assert body["answer_source"] == "ollama"
    assert body["model"] == "test-model"
