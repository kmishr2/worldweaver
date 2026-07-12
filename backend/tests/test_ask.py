from fastapi.testclient import TestClient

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


def test_ask_returns_grounded_answer_with_citations() -> None:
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
    assert "could not find relevant saved lore" in body["answer"]


def test_ask_requires_existing_world() -> None:
    with TestClient(app) as client:
        response = client.post(
            "/worlds/999/ask",
            json={"question": "Who is Mira?"},
        )

    assert response.status_code == 404
    assert response.json()["detail"] == "World not found"

