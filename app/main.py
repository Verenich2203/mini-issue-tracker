"""Фабрика застосунку. Робоча база: data/app.db."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI

from app.database import Database
from app.routes import add_error_handlers, router
from app.services import IssueService
from app.triage import TriageService

DEFAULT_DB = Path(__file__).resolve().parent.parent / "data" / "app.db"


def create_app(
    db_path: str | Path = DEFAULT_DB, triage: TriageService | None = None
) -> FastAPI:
    """triage не задано: provider=disabled, рекомендації дають правила без мережі."""
    db = Database(db_path)

    @asynccontextmanager
    async def lifespan(_: FastAPI) -> AsyncIterator[None]:
        # База створюється під час запуску, а не імпорту, тому тести
        # можуть імпортувати модуль, не торкаючись data/app.db.
        db.init()
        yield

    app = FastAPI(title="Mini Issue Tracker", version="1.0", lifespan=lifespan)
    app.state.service = IssueService(db, triage or TriageService())
    add_error_handlers(app)
    app.include_router(router)
    return app


app = create_app()
