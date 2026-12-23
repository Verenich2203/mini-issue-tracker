"""Бізнес-правила Mini Issue Tracker. Шар не знає про HTTP."""

import sqlite3
from datetime import UTC, datetime

from app import database
from app.database import Database
from app.triage import TriageRun, TriageService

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
    def __init__(self, field: str, user_id: int) -> None:
        self.field = field
        super().__init__(f"Користувача {user_id} немає в довіднику")


def matches_status(issue: dict, value: str | None) -> bool:
    return value is None or issue["status"] == value


def matches_priority(issue: dict, value: str | None) -> bool:
    return value is None or issue["priority"] == value


def utc_now() -> str:
    return datetime.now(UTC).isoformat(timespec="microseconds").replace("+00:00", "Z")


def require_issue(conn: sqlite3.Connection, issue_id: int) -> dict:
    issue = database.select_issue(conn, issue_id)
    if issue is None:
        raise IssueNotFound(issue_id)
    return issue


def require_user(conn: sqlite3.Connection, field: str, user_id: int) -> None:
    if not database.user_exists(conn, user_id):
        raise UnknownUser(field, user_id)


class IssueService:
    def __init__(self, db: Database, triage: TriageService) -> None:
        self.db = db
        self.triage = triage

    def list_users(self) -> list[dict]:
        with self.db.transaction() as conn:
            return database.select_users(conn)

    def create_issue(self, title: str, description: str, priority: str) -> dict:
        with self.db.transaction() as conn:
            issue_id = database.insert_issue(conn, title, description, priority, utc_now())
            return require_issue(conn, issue_id)

    def list_issues(self, status: str | None = None, priority: str | None = None) -> list[dict]:
        with self.db.transaction() as conn:
            issues = database.select_issues(conn)
        return [
            issue
            for issue in issues
            if matches_status(issue, status) and matches_priority(issue, priority)
        ]

    def get_issue(self, issue_id: int) -> dict:
        with self.db.transaction() as conn:
            return require_issue(conn, issue_id)

    def update_issue(self, issue_id: int, changes: dict) -> dict:
        """changes містить лише передані клієнтом поля, вже перевірені схемою."""
        with self.db.transaction() as conn:
            # Усі перевірки (порядок O-06) виконуються до єдиного запису (P-08).
            issue = require_issue(conn, issue_id)
            if changes.get("assignee_id") is not None:
                require_user(conn, "assignee_id", changes["assignee_id"])
            if issue["status"] == "CLOSED":
                raise IssueClosed(issue_id)
            database.update_issue(conn, {**issue, **changes})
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

    def add_comment(self, issue_id: int, author_id: int, text: str) -> dict:
        with self.db.transaction() as conn:
            require_issue(conn, issue_id)
            require_user(conn, "author_id", author_id)
            return database.insert_comment(conn, issue_id, author_id, text, utc_now())

    def list_comments(self, issue_id: int) -> list[dict]:
        with self.db.transaction() as conn:
            require_issue(conn, issue_id)
            return database.select_comments(conn, issue_id)

    def suggest_triage(self, issue_id: int) -> TriageRun:
        """Лише читає заявку: з'єднання з БД закрито до звернення до провайдера."""
        issue = self.get_issue(issue_id)
        return self.triage.suggest(issue["title"], issue["description"])
