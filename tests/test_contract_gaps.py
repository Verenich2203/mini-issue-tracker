"""Прогалини T0, закриті в ЛР3 на основі відповіді AI (reports/lr3/t-ai-draft.txt).

Позначка після номера критерію: AI, якщо тест прийнято без змістовних правок;
AI+правка, якщо його змінено. Причини описано в docs/lab-03.md.
"""

import pytest
from fastapi.testclient import TestClient

from app.main import create_app


@pytest.mark.parametrize(("length", "code"), [(2000, 201), (2001, 422)])
def test_description_length_boundary(client, length, code):  # AC-01-03, AI
    description = "a" * length
    response = client.post("/issues", json={"title": "Валідна назва", "description": description})
    assert response.status_code == code
    saved = [issue["description"] for issue in client.get("/issues").json()]
    assert saved == ([description] if code == 201 else [])


@pytest.mark.parametrize(
    "extra",
    [
        {"id": 999},
        {"created_at": "2020-01-01T00:00:00.000000Z"},
        {"status": "CLOSED"},
        {"assignee_id": 1},
        {"unknown_field": "zzz"},
    ],
)
def test_create_rejects_extra_fields(client, extra):  # AC-01-04, AI+правка
    response = client.post("/issues", json={"title": "Коректна назва", **extra})
    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["body", *extra]
    assert client.get("/issues").json() == []


@pytest.mark.parametrize("status", ["open", "urgent"])
def test_filter_unknown_status_422(client, status):  # AC-03-04, AI
    response = client.get("/issues", params={"status": status})
    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["query", "status"]


def test_apostrophe_in_title_preserved(client):  # AC-02-02, AI+правка
    # POST без фікстури: код 201 є частиною перевірки, а не підготовкою.
    response = client.post("/issues", json={"title": "O'Brien"})
    assert response.status_code == 201
    saved = client.get(f"/issues/{response.json()['id']}").json()
    assert saved["title"] == "O'Brien"


def test_comment_survives_restart(client, make_issue, db_path):  # AC-07-05, AI
    issue = make_issue("Заявка з коментарем")
    url = f"/issues/{issue['id']}/comments"
    comment = client.post(url, json={"author_id": 1, "text": "Важливий коментар"}).json()
    with TestClient(create_app(db_path)) as restarted:
        assert restarted.get(f"/issues/{issue['id']}").json() == issue
        assert restarted.get(url).json() == [comment]


def test_patch_atomic_when_service_rejects(client, make_issue):  # AC-05-04, AI+правка
    # Невідомого виконавця відхиляє сервіс, а не схема, тому саме тут можливий частковий запис.
    issue = make_issue("Назва", description="опис", priority="medium")
    url = f"/issues/{issue['id']}"
    before = client.patch(url, json={"assignee_id": 1}).json()
    response = client.patch(
        url,
        json={"title": "Інша", "description": "інший", "priority": "high", "assignee_id": 999},
    )
    assert response.status_code == 422
    assert client.get(url).json() == before
