from fastapi.testclient import TestClient

from app.main import app


def test_create_and_list_worlds() -> None:
    with TestClient(app) as client:
        create_response = client.post(
            "/worlds",
            json={
                "name": "The Moonsteel Kingdoms",
                "genre": "Fantasy",
                "premise": "A fractured realm ruled by lunar magic.",
                "tone": "mythic, political, mysterious",
            },
        )
        list_response = client.get("/worlds")

    assert create_response.status_code == 201
    created_world = create_response.json()
    assert created_world["id"] == 1
    assert created_world["name"] == "The Moonsteel Kingdoms"

    assert list_response.status_code == 200
    assert list_response.json()[0]["name"] == "The Moonsteel Kingdoms"


def test_create_and_list_lore_entries() -> None:
    with TestClient(app) as client:
        world_response = client.post(
            "/worlds",
            json={
                "name": "The Moonsteel Kingdoms",
                "genre": "Fantasy",
                "premise": "A fractured realm ruled by lunar magic.",
                "tone": "mythic",
            },
        )
        world_id = world_response.json()["id"]

        lore_response = client.post(
            f"/worlds/{world_id}/lore-entries",
            json={
                "title": "Mira Valen",
                "type": "character",
                "body": "Mira Valen is heir to the Moon Throne.",
                "tags": ["royalty", "moon-throne"],
                "importance": 5,
                "status": "canon",
            },
        )
        list_response = client.get(f"/worlds/{world_id}/lore-entries")

    assert lore_response.status_code == 201
    created_lore = lore_response.json()
    assert created_lore["world_id"] == world_id
    assert created_lore["title"] == "Mira Valen"
    assert created_lore["tags"] == ["royalty", "moon-throne"]

    assert list_response.status_code == 200
    assert list_response.json()[0]["body"] == "Mira Valen is heir to the Moon Throne."


def test_lore_entry_requires_existing_world() -> None:
    with TestClient(app) as client:
        response = client.post(
            "/worlds/999/lore-entries",
            json={
                "title": "Impossible Entry",
                "type": "note",
                "body": "This should not attach to a missing world.",
            },
        )

    assert response.status_code == 404
    assert response.json()["detail"] == "World not found"
