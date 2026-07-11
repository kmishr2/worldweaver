from pathlib import Path

import pytest

from app import database


@pytest.fixture(autouse=True)
def use_test_database(tmp_path: Path) -> None:
    database.DATABASE_PATH = tmp_path / "test-worldweaver.db"

