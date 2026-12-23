"""Схеми запитів і відповідей: форма даних за розділом 4 docs/requirements.md."""

from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

Status = Literal["OPEN", "IN_PROGRESS", "CLOSED"]
Priority = Literal["low", "medium", "high"]
Title = Annotated[str, StringConstraints(strip_whitespace=True, min_length=3, max_length=120)]
Description = Annotated[str, StringConstraints(max_length=2000)]


class Input(BaseModel):
    """Спільні правила входу D-15 і D-16: без зайвих полів і приведення типів."""

    model_config = ConfigDict(extra="forbid", strict=True)


class IssueCreate(Input):
    title: Title
    description: Description = ""
    priority: Priority = "medium"


class UserOut(BaseModel):
    id: int
    name: str


class IssueOut(BaseModel):
    id: int = Field(gt=0)
    title: str
    description: str
    status: Status
    priority: Priority
    assignee_id: int | None
    created_at: str
