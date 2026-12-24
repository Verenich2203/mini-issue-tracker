"""Додатковий сценарій ЛР3. Не входить до зафіксованого T1."""


def test_filters_follow_changes(client, make_issue):  # AC-03-01, AC-03-02, AC-04-01, AC-05-01
    issue = make_issue(priority="low")
    make_issue(title="Інша заявка", priority="low")
    url = f"/issues/{issue['id']}"

    def found(**params):
        response = client.get("/issues", params=params)
        assert response.status_code == 200
        return [item["id"] for item in response.json()]

    assert found(status="OPEN", priority="high") == []
    assert client.patch(url, json={"priority": "high"}).status_code == 200
    assert found(status="OPEN", priority="high") == [issue["id"]]

    assert client.patch(f"{url}/status", json={"status": "CLOSED"}).status_code == 200
    assert found(status="OPEN", priority="high") == []
    assert found(status="CLOSED", priority="high") == [issue["id"]]
