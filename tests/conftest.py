import pytest
from fastapi.testclient import TestClient

from app.main import create_app


@pytest.fixture
def db_path(tmp_path):
    """Окремий файл SQLite для кожного тесту."""
    return tmp_path / "test.db"


@pytest.fixture
def client(db_path):
    with TestClient(create_app(db_path)) as test_client:
        yield test_client


@pytest.fixture
def make_issue(client):
    """Створює заявку й повертає її JSON."""

    def make(title="Тестова заявка", **fields):
        response = client.post("/issues", json={"title": title, **fields})
        assert response.status_code == 201, response.text
        return response.json()

    return make
