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


def test_patch_single_field_keeps_rest(client, make_issue):  # T07, AC-05-01
    issue = make_issue("Назва", description="опис", priority="low")
    response = client.patch(f"/issues/{issue['id']}", json={"priority": "high"})
    assert response.status_code == 200
    assert response.json() == {**issue, "priority": "high"}


@pytest.mark.parametrize("field", ["title", "description", "priority"])
def test_patch_null_rejected(client, make_issue, field):  # T07, AC-05-02
    issue = make_issue("Назва")
    response = client.patch(f"/issues/{issue['id']}", json={field: None})
    assert response.status_code == 422
    assert client.get(f"/issues/{issue['id']}").json() == issue


@pytest.mark.parametrize(
    "body", [{}, {"unknown": 1}, {"status": "OPEN"}, {"id": 5}, {"created_at": "x"}]
)
def test_patch_empty_or_forbidden_body(client, make_issue, body):  # T14, AC-05-03
    issue = make_issue("Назва")
    response = client.patch(f"/issues/{issue['id']}", json=body)
    assert response.status_code == 422
    assert client.get(f"/issues/{issue['id']}").json() == issue


def test_patch_mixed_valid_invalid_rejects_all(client, make_issue):  # T08, AC-05-04
    issue = make_issue("Назва", priority="low")
    response = client.patch(
        f"/issues/{issue['id']}", json={"priority": "high", "assignee_id": 999}
    )
    assert response.status_code == 422
    assert client.get(f"/issues/{issue['id']}").json() == issue


def test_patch_closed_issue_forbidden(client, make_issue):  # AC-05-05
    issue = make_issue("Назва")
    client.patch(f"/issues/{issue['id']}/status", json={"status": "CLOSED"})
    response = client.patch(f"/issues/{issue['id']}", json={"title": "Нова назва"})
    assert response.status_code == 409
    assert client.get(f"/issues/{issue['id']}").json()["title"] == "Назва"


def test_patch_same_values_succeeds(client, make_issue):  # T07, AC-05-06
    issue = make_issue("Назва", priority="low")
    response = client.patch(f"/issues/{issue['id']}", json={"priority": "low"})
    assert response.status_code == 200
    assert response.json() == issue


@pytest.mark.parametrize("assignee_id", [1, 2])
def test_assign_known_user(client, make_issue, assignee_id):  # T08, AC-06-01
    issue = make_issue("Назва")
    response = client.patch(f"/issues/{issue['id']}", json={"assignee_id": assignee_id})
    assert response.status_code == 200
    assert response.json()["assignee_id"] == assignee_id


def test_unassign_with_null(client, make_issue):  # T08, AC-06-02
    issue = make_issue("Назва")
    client.patch(f"/issues/{issue['id']}", json={"assignee_id": 1})
    response = client.patch(f"/issues/{issue['id']}", json={"assignee_id": None})
    assert response.status_code == 200
    assert response.json()["assignee_id"] is None


@pytest.mark.parametrize("assignee_id", [0, -1, 2**63, "1", True])
def test_assign_malformed_user_id(client, make_issue, assignee_id):  # T08, AC-06-03
    issue = make_issue("Назва")
    response = client.patch(f"/issues/{issue['id']}", json={"assignee_id": assignee_id})
    assert response.status_code == 422
    assert client.get(f"/issues/{issue['id']}").json() == issue


def test_assign_unknown_user_keeps_previous(client, make_issue):  # T08, AC-06-03
    issue = make_issue("Назва")
    client.patch(f"/issues/{issue['id']}", json={"assignee_id": 1})
    response = client.patch(f"/issues/{issue['id']}", json={"assignee_id": 999})
    assert response.status_code == 422
    assert response.json() == {
        "detail": [
            {
                "loc": ["body", "assignee_id"],
                "msg": "Користувача 999 немає в довіднику",
                "type": "unknown_user",
            }
        ]
    }
    assert client.get(f"/issues/{issue['id']}").json()["assignee_id"] == 1


@pytest.mark.parametrize(
    ("start", "target"), [("OPEN", "IN_PROGRESS"), ("OPEN", "CLOSED"), ("IN_PROGRESS", "CLOSED")]
)
def test_allowed_status_transition(client, make_issue, start, target):  # T09, AC-04-01
    issue = make_issue("Назва")
    if start != "OPEN":
        client.patch(f"/issues/{issue['id']}/status", json={"status": start})
    response = client.patch(f"/issues/{issue['id']}/status", json={"status": target})
    assert response.status_code == 200
    assert response.json()["status"] == target
    assert client.get(f"/issues/{issue['id']}").json()["status"] == target


def test_closed_to_open_forbidden(client, make_issue):  # T10, AC-04-02
    issue = make_issue("Назва")
    client.patch(f"/issues/{issue['id']}/status", json={"status": "CLOSED"})
    response = client.patch(f"/issues/{issue['id']}/status", json={"status": "OPEN"})
    assert response.status_code == 409
    assert response.json() == {"detail": "Перехід CLOSED → OPEN заборонено"}
    assert client.get(f"/issues/{issue['id']}").json()["status"] == "CLOSED"


@pytest.mark.parametrize(
    ("start", "target"), [("IN_PROGRESS", "OPEN"), ("CLOSED", "IN_PROGRESS")]
)
def test_other_forbidden_transitions(client, make_issue, start, target):  # T10, AC-04-03
    issue = make_issue("Назва")
    client.patch(f"/issues/{issue['id']}/status", json={"status": start})
    response = client.patch(f"/issues/{issue['id']}/status", json={"status": target})
    assert response.status_code == 409
    assert client.get(f"/issues/{issue['id']}").json()["status"] == start


@pytest.mark.parametrize("status", ["OPEN", "IN_PROGRESS", "CLOSED"])
def test_same_status_is_noop_success(client, make_issue, status):  # T09, AC-04-04
    issue = make_issue("Назва")
    if status != "OPEN":
        client.patch(f"/issues/{issue['id']}/status", json={"status": status})
    before = client.get(f"/issues/{issue['id']}").json()
    response = client.patch(f"/issues/{issue['id']}/status", json={"status": status})
    assert response.status_code == 200
    assert response.json() == before


@pytest.mark.parametrize("body", [{}, {"status": None}, {"status": "open"}, {"status": "DONE"}])
def test_invalid_status_value(client, make_issue, body):  # AC-04-05
    issue = make_issue("Назва")
    response = client.patch(f"/issues/{issue['id']}/status", json=body)
    assert response.status_code == 422
    assert client.get(f"/issues/{issue['id']}").json()["status"] == "OPEN"


def test_unknown_user_checked_before_closed_state(client, make_issue):  # O-06
    issue = make_issue("Назва")
    client.patch(f"/issues/{issue['id']}/status", json={"status": "CLOSED"})
    response = client.patch(f"/issues/{issue['id']}", json={"assignee_id": 999})
    assert response.status_code == 422
    assert response.json()["detail"][0]["type"] == "unknown_user"


def test_patch_unknown_issue_404(client):  # O-06
    response = client.patch("/issues/999", json={"title": "Нова"})
    assert response.status_code == 404
    response = client.patch("/issues/999/status", json={"status": "CLOSED"})
    assert response.status_code == 404


@pytest.fixture
def four_issues(client, make_issue):
    """Чотири заявки з різними поєднаннями статусу й пріоритету."""
    issues = {}
    for status, priority in [
        ("OPEN", "high"),
        ("OPEN", "low"),
        ("CLOSED", "high"),
        ("IN_PROGRESS", "medium"),
    ]:
        issue_id = make_issue(f"{status} {priority}", priority=priority)["id"]
        client.patch(f"/issues/{issue_id}/status", json={"status": status})
        issues[status, priority] = issue_id
    return issues


def ids(response):
    assert response.status_code == 200
    return [issue["id"] for issue in response.json()]


def test_filter_by_status(client, four_issues):  # T04, AC-03-01
    expected = [four_issues["OPEN", "high"], four_issues["OPEN", "low"]]
    assert ids(client.get("/issues", params={"status": "OPEN"})) == expected


def test_filter_no_match_empty_list(client, make_issue):  # T04, AC-03-03
    make_issue()
    assert ids(client.get("/issues", params={"status": "CLOSED"})) == []


def test_filter_by_priority(client, four_issues):  # T05, AC-03-01
    expected = [four_issues["OPEN", "high"], four_issues["CLOSED", "high"]]
    assert ids(client.get("/issues", params={"priority": "high"})) == expected


@pytest.mark.parametrize("params", [{"priority": "urgent"}, {"priority": "HIGH"}])
def test_filter_unknown_priority_422(client, params):  # T05, AC-03-04
    response = client.get("/issues", params=params)
    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["query", "priority"]


def test_filters_combined_with_and(client, four_issues):  # T06, AC-03-02
    params = {"status": "OPEN", "priority": "high"}
    assert ids(client.get("/issues", params=params)) == [four_issues["OPEN", "high"]]
