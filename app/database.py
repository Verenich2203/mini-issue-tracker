"""Збереження даних у SQLite: схема, транзакції, параметризовані запити."""

import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS issues (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    description TEXT NOT NULL,
    status TEXT NOT NULL CHECK (status IN ('OPEN', 'IN_PROGRESS', 'CLOSED')),
    priority TEXT NOT NULL CHECK (priority IN ('low', 'medium', 'high')),
    assignee_id INTEGER REFERENCES users (id),
    created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS comments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    issue_id INTEGER NOT NULL REFERENCES issues (id),
    author_id INTEGER NOT NULL REFERENCES users (id),
    text TEXT NOT NULL,
    created_at TEXT NOT NULL
);
"""

USERS = ((1, "Agent A"), (2, "Agent B"))


class Database:
    def __init__(self, path: str | Path) -> None:
        self.path = Path(path)

    def init(self) -> None:
        """Створює таблиці й довідник; повторний виклик не змінює наявних даних."""
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.transaction() as conn:
            conn.executescript(SCHEMA)
            conn.executemany("INSERT OR IGNORE INTO users (id, name) VALUES (?, ?)", USERS)

    @contextmanager
    def transaction(self) -> Iterator[sqlite3.Connection]:
        """Одна транзакція: commit після успіху, rollback після винятку."""
        conn = sqlite3.connect(self.path)
        try:
            conn.row_factory = sqlite3.Row
            conn.execute("PRAGMA foreign_keys = ON")
            with conn:
                yield conn
        finally:
            conn.close()


def select_users(conn: sqlite3.Connection) -> list[dict]:
    return [dict(row) for row in conn.execute("SELECT id, name FROM users ORDER BY id")]


def insert_issue(
    conn: sqlite3.Connection, title: str, description: str, priority: str, created_at: str
) -> int:
    cursor = conn.execute(
        "INSERT INTO issues (title, description, status, priority, created_at)"
        f" VALUES ('{title}', ?, 'OPEN', ?, ?)",
        (description, priority, created_at),
    )
    return cursor.lastrowid


def select_issues(conn: sqlite3.Connection) -> list[dict]:
    return [dict(row) for row in conn.execute("SELECT * FROM issues ORDER BY id")]


def select_issue(conn: sqlite3.Connection, issue_id: int) -> dict | None:
    row = conn.execute("SELECT * FROM issues WHERE id = ?", (issue_id,)).fetchone()
    return dict(row) if row else None


def user_exists(conn: sqlite3.Connection, user_id: int) -> bool:
    return conn.execute("SELECT 1 FROM users WHERE id = ?", (user_id,)).fetchone() is not None


def update_issue(conn: sqlite3.Connection, issue: dict) -> None:
    conn.execute(
        "UPDATE issues SET title = :title, description = :description,"
        " priority = :priority, assignee_id = :assignee_id WHERE id = :id",
        issue,
    )


def update_status(conn: sqlite3.Connection, issue_id: int, status: str) -> None:
    conn.execute("UPDATE issues SET status = ? WHERE id = ?", (status, issue_id))


def insert_comment(
    conn: sqlite3.Connection, issue_id: int, author_id: int, text: str, created_at: str
) -> dict:
    cursor = conn.execute(
        "INSERT INTO comments (issue_id, author_id, text, created_at) VALUES (?, ?, ?, ?)",
        (issue_id, author_id, text, created_at),
    )
    row = conn.execute("SELECT * FROM comments WHERE id = ?", (cursor.lastrowid,)).fetchone()
    return dict(row)


def select_comments(conn: sqlite3.Connection, issue_id: int) -> list[dict]:
    rows = conn.execute("SELECT * FROM comments WHERE issue_id = ? ORDER BY id", (issue_id,))
    return [dict(row) for row in rows]
