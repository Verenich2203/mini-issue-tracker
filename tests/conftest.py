import pytest
from fastapi.testclient import TestClient

from app.main import create_app
from app.triage import TriageService

TRI_03 = "Колір рамки кнопки відрізняється від макета. Кнопка та всі інші функції працюють."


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


@pytest.fixture
def triage_case(db_path):
    """Заявка з виконавцем і коментарем: виклик triage не має змінити ні її, ні коментарів."""
    clients = []

    def start(provider, algorithm="base", description=TRI_03, title="Навчальна заявка", **kwargs):
        service = TriageService(provider=provider, algorithm=algorithm, **kwargs)
        client = TestClient(create_app(db_path, triage=service))
        client.__enter__()
        clients.append(client)
        body = {"title": title, "description": description}
        url = f"/issues/{client.post('/issues', json=body).json()['id']}"
        client.patch(url, json={"assignee_id": 1})
        client.post(f"{url}/comments", json={"author_id": 1, "text": "Бачу те саме"})
        before = client.get(url).json(), client.get(f"{url}/comments").json()
        assert len(before[1]) == 1
        response = client.post(f"{url}/triage")
        assert response.status_code == 200, response.text
        assert (client.get(url).json(), client.get(f"{url}/comments").json()) == before
        return response.json()

    yield start
    for client in clients:
        client.__exit__(None, None, None)
