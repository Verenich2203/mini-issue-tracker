"""Бізнес-правила Mini Issue Tracker. Шар не знає про HTTP."""

from app import database
from app.database import Database


class IssueService:
    def __init__(self, db: Database) -> None:
        self.db = db

    def list_users(self) -> list[dict]:
        with self.db.transaction() as conn:
            return database.select_users(conn)
