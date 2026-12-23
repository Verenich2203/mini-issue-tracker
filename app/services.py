"""Бізнес-правила Mini Issue Tracker. Шар не знає про HTTP."""

import sqlite3
from datetime import UTC, datetime

from app import database
from app.database import Database
from app.schemas import IssueUpdate

ALLOWED_TRANSITIONS: dict[str, set[str]] = {
    "OPEN": {"OPEN", "IN_PROGRESS", "CLOSED"},
    "IN_PROGRESS": {"IN_PROGRESS", "CLOSED"},
    "CLOSED": {"CLOSED"},
}


class IssueNotFound(Exception):
    def __init__(self, issue_id: int) -> None:
        super().__init__(f"Заявку {issue_id} не знайдено")


class Conflict(Exception):
    """Операція суперечить стану заявки (O-04)."""


class IssueClosed(Conflict):
    def __init__(self, issue_id: int) -> None:
        super().__init__(f"Заявку {issue_id} закрито: редагування заборонено")


class InvalidTransition(Conflict):
    def __init__(self, current: str, new: str) -> None:
        super().__init__(f"Перехід {current} → {new} заборонено")


class UnknownUser(Exception):
    def __init__(self, user_id: int) -> None:
        self.user_id = user_id
        super().__init__(f"Користувача {user_id} немає в довіднику")


def utc_now() -> str:
    return datetime.now(UTC).isoformat(timespec="microseconds").replace("+00:00", "Z")


def require_issue(conn: sqlite3.Connection, issue_id: int) -> dict:
    issue = database.select_issue(conn, issue_id)
    if issue is None:
        raise IssueNotFound(issue_id)
    return issue


class IssueService:
    def __init__(self, db: Database) -> None:
        self.db = db

    def list_users(self) -> list[dict]:
        with self.db.transaction() as conn:
            return database.select_users(conn)

    def create_issue(self, title: str, description: str, priority: str) -> dict:
        with self.db.transaction() as conn:
            issue_id = database.insert_issue(conn, title, description, priority, utc_now())
            return require_issue(conn, issue_id)

    def list_issues(self) -> list[dict]:
        with self.db.transaction() as conn:
            return database.select_issues(conn)

    def get_issue(self, issue_id: int) -> dict:
        with self.db.transaction() as conn:
            return require_issue(conn, issue_id)

    def update_issue(self, issue_id: int, changes: IssueUpdate) -> dict:
        with self.db.transaction() as conn:
            issue = require_issue(conn, issue_id)
            fields = {}
            # O-06: наявність заявки → існування користувача → стан заявки.
            if "assignee_id" in changes.model_fields_set:
                if changes.assignee_id is not None and not database.user_exists(
                    conn, changes.assignee_id
                ):
                    raise UnknownUser(changes.assignee_id)
                fields["assignee_id"] = changes.assignee_id
            if issue["status"] == "CLOSED":
                raise IssueClosed(issue_id)
            for name in ("title", "description", "priority"):
                if name in changes.model_fields_set:
                    fields[name] = getattr(changes, name)
            database.update_issue(conn, issue_id, fields)
            return require_issue(conn, issue_id)

    def update_status(self, issue_id: int, new_status: str) -> dict:
        with self.db.transaction() as conn:
            issue = require_issue(conn, issue_id)
            current = issue["status"]
            if new_status not in ALLOWED_TRANSITIONS[current]:
                raise InvalidTransition(current, new_status)
            if new_status != current:
                database.update_status(conn, issue_id, new_status)
            return require_issue(conn, issue_id)
