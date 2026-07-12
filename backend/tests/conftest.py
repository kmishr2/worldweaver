from pathlib import Path

import pytest

from app import database


@pytest.fixture(autouse=True)
def use_test_database(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    database.DATABASE_PATH = tmp_path / "test-worldweaver.db"
    monkeypatch.setenv("EMBEDDING_PROVIDER", "local")
    monkeypatch.setenv("LLM_PROVIDER", "local")
