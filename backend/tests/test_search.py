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
    client.post(
        f"/worlds/{world_id}/lore-entries",
        json={
            "title": "Iron Court",
            "type": "faction",
            "body": "The Iron Court controls the eastern citadel and its trade gates.",
            "tags": ["politics"],
            "importance": 4,
            "status": "canon",
        },
    )

    return world_id


def test_search_returns_relevant_lore_chunk() -> None:
    with TestClient(app) as client:
        world_id = _create_world_with_lore(client)
        response = client.post(
            f"/worlds/{world_id}/search",
            json={"query": "moon throne heir", "limit": 3},
        )

    assert response.status_code == 200
    results = response.json()
    assert results[0]["lore_entry_title"] == "Mira Valen"
    assert "Moon Throne" in results[0]["text"]
    assert results[0]["score"] > 0


def test_reindex_recreates_searchable_chunks() -> None:
    with TestClient(app) as client:
        world_id = _create_world_with_lore(client)
        reindex_response = client.post(f"/worlds/{world_id}/reindex")
        search_response = client.post(
            f"/worlds/{world_id}/search",
            json={"query": "eastern citadel trade", "limit": 1},
        )

    assert reindex_response.status_code == 200
    assert reindex_response.json()["chunk_count"] == 2
    assert search_response.status_code == 200
    assert search_response.json()[0]["lore_entry_title"] == "Iron Court"


def test_search_requires_existing_world() -> None:
    with TestClient(app) as client:
        response = client.post(
            "/worlds/999/search",
            json={"query": "missing world"},
        )

    assert response.status_code == 404
    assert response.json()["detail"] == "World not found"

