"""Заявки: створення, читання, зміни, фільтри. T-xx: сценарії з методички ЛР2."""

import pytest
from fastapi.testclient import TestClient

from app.main import create_app


def test_create_minimal_defaults(client):  # T01, AC-01-01
    response = client.post("/issues", json={"title": "Кнопка не працює"})
    assert response.status_code == 201
    issue = response.json()
    assert issue.pop("id") > 0
    assert issue.pop("created_at").endswith("Z")
    assert issue == {
        "title": "Кнопка не працює",
        "description": "",
        "status": "OPEN",
        "priority": "medium",
        "assignee_id": None,
    }


@pytest.mark.parametrize(("length", "code"), [(2, 422), (3, 201), (120, 201), (121, 422)])
def test_title_length_boundaries(client, length, code):  # T02, AC-01-02
    title = "я" * length
    response = client.post("/issues", json={"title": f"  {title}  "})
    assert response.status_code == code
    assert [issue["title"] for issue in client.get("/issues").json()] == (
        [title] if code == 201 else []
    )


def test_list_in_creation_order(client, make_issue):  # T03, AC-02-01
    created = [make_issue("Перша"), make_issue("Друга", description="опис", priority="low")]
    assert client.get("/issues").json() == created


def test_get_returns_created_issue(client, make_issue):  # T03, AC-02-02
    make_issue("Інша")
    issue = make_issue("Потрібна")
    response = client.get(f"/issues/{issue['id']}")
    assert response.status_code == 200
    assert response.json() == issue


def test_get_unknown_issue_404(client):  # T03, AC-02-03
    response = client.get("/issues/999")
    assert response.status_code == 404
    assert response.json() == {"detail": "Заявку 999 не знайдено"}


def test_data_survives_restart(client, make_issue, db_path):  # T13, AC-07-05
    issue = make_issue("Лишається після перезапуску")
    with TestClient(create_app(db_path)) as restarted:
        assert restarted.get(f"/issues/{issue['id']}").json() == issue
