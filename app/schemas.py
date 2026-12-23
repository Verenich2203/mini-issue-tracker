"""Схеми запитів і відповідей: форма даних за розділом 4 docs/requirements.md."""

from pydantic import BaseModel


class UserOut(BaseModel):
    id: int
    name: str
