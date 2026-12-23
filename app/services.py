"""Бізнес-правила Mini Issue Tracker. Шар не знає про HTTP."""

import sqlite3
from datetime import UTC, datetime

from app import database
from app.database import Database


class IssueNotFound(Exception):
    def __init__(self, issue_id: int) -> None:
        super().__init__(f"Заявку {issue_id} не знайдено")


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
