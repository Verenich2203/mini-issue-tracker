from fastapi.testclient import TestClient

from app.main import create_app


def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_users_directory(client, db_path):
    expected = [{"id": 1, "name": "Agent A"}, {"id": 2, "name": "Agent B"}]
    assert client.get("/users").json() == expected
    # Повторна ініціалізація тієї самої бази не дублює довідник.
    with TestClient(create_app(db_path)) as restarted:
        assert restarted.get("/users").json() == expected
