"""Власні доповнення ЛР3: повна матриця станів, межі, порядок перевірок, вигляд помилок."""

import pytest

STATUSES = ("OPEN", "IN_PROGRESS", "CLOSED")
ALLOWED = {("OPEN", "IN_PROGRESS"), ("OPEN", "CLOSED"), ("IN_PROGRESS", "CLOSED")}


@pytest.mark.parametrize("start", STATUSES)
@pytest.mark.parametrize("target", STATUSES)
def test_status_matrix(client, make_issue, start, target):  # S-01..S-03, AC-04-01..04
    url = f"/issues/{make_issue()['id']}"
    before = client.patch(f"{url}/status", json={"status": start}).json()
    assert before["status"] == start
    response = client.patch(f"{url}/status", json={"status": target})
    allowed = start == target or (start, target) in ALLOWED
    assert response.status_code == (200 if allowed else 409)
    assert client.get(url).json() == {**before, "status": target if allowed else start}


def test_patch_title_trimmed_with_apostrophe(client, make_issue):  # D-02, AC-05-01
    issue = make_issue()
    url = f"/issues/{issue['id']}"
    assert client.patch(url, json={"title": "  It's fixed  "}).status_code == 200
    assert client.get(url).json() == {**issue, "title": "It's fixed"}


def test_description_not_trimmed(client, make_issue):  # D-03, Q-04
    issue = make_issue(description="  відступ\n")
    assert client.get(f"/issues/{issue['id']}").json()["description"] == "  відступ\n"


@pytest.mark.parametrize("body", [{"title": None}, {"title": "Назва", "description": None}, {}])
def test_create_null_or_missing_422(client, body):  # D-02, D-03
    assert client.post("/issues", json=body).status_code == 422
    assert client.get("/issues").json() == []


@pytest.mark.parametrize("length", [1, 1000])
def test_comment_length_accepted_boundaries(client, make_issue, length):  # D-11, AC-07-02
    url = f"/issues/{make_issue()['id']}/comments"
    assert client.post(url, json={"author_id": 2, "text": "я" * length}).status_code == 201
    assert len(client.get(url).json()[0]["text"]) == length


def test_comments_belong_to_their_issue(client, make_issue):  # R-01, AC-07-01
    first, second = make_issue(), make_issue()
    client.post(f"/issues/{first['id']}/comments", json={"author_id": 1, "text": "Перша"})
    assert client.get(f"/issues/{second['id']}/comments").json() == []


def test_form_checked_before_issue_exists(client):  # O-06
    assert client.patch("/issues/999", json={"title": "x"}).status_code == 422
    assert client.patch("/issues/999", json={"assignee_id": 999}).status_code == 404


@pytest.mark.parametrize("issue_id", ["0", "-1", "abc", str(2**63)])
def test_malformed_issue_id_422(client, issue_id):  # api-contract, «Спільне»
    response = client.get(f"/issues/{issue_id}")
    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["path", "issue_id"]


def test_validation_error_shape(client):  # NFR-02
    response = client.post("/issues", json={"title": "ab"})
    assert [sorted(item) for item in response.json()["detail"]] == [["loc", "msg", "type"]]
    assert response.json()["detail"][0]["loc"] == ["body", "title"]
