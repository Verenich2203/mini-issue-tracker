"""Коментарі. T-xx: сценарії з методички ЛР2."""

import pytest


def test_add_comment(client, make_issue):  # T11, AC-07-01
    issue = make_issue()
    url = f"/issues/{issue['id']}/comments"
    first = client.post(url, json={"author_id": 1, "text": "  Відтворюється  "})
    assert first.status_code == 201
    comment = first.json()
    assert comment["created_at"].endswith("Z")
    assert (comment["issue_id"], comment["author_id"], comment["text"]) == (
        issue["id"],
        1,
        "Відтворюється",
    )
    second = client.post(url, json={"author_id": 2, "text": "Беру в роботу"}).json()
    assert client.get(url).json() == [comment, second]


@pytest.mark.parametrize(
    "body",
    [
        {"author_id": 1, "text": ""},
        {"author_id": 1, "text": "   "},
        {"author_id": 1, "text": "я" * 1001},
        {"author_id": 3, "text": "Невідомий автор"},
        {"text": "Без автора"},
    ],
)
def test_comment_invalid_422(client, make_issue, body):  # T11, AC-07-02
    url = f"/issues/{make_issue()['id']}/comments"
    assert client.post(url, json=body).status_code == 422
    assert client.get(url).json() == []


def test_comment_unknown_issue_404(client):  # T12, AC-07-03
    response = client.post("/issues/999/comments", json={"author_id": 1, "text": "Текст"})
    assert response.status_code == 404


def test_comments_list_unknown_issue_404(client):  # T12, AC-07-03
    assert client.get("/issues/999/comments").status_code == 404


def test_comment_closed_issue(client, make_issue):  # T12, AC-07-04
    issue = make_issue()
    client.patch(f"/issues/{issue['id']}/status", json={"status": "CLOSED"})
    response = client.post(
        f"/issues/{issue['id']}/comments", json={"author_id": 1, "text": "Після закриття"}
    )
    assert response.status_code == 201
