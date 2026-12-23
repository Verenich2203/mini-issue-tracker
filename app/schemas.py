"""Схеми запитів і відповідей: форма даних за розділом 4 docs/requirements.md."""

from typing import Annotated, Literal

from pydantic import (
    BaseModel,
    BeforeValidator,
    ConfigDict,
    Field,
    StringConstraints,
    model_validator,
)

from app.triage import Suggestion

Status = Literal["OPEN", "IN_PROGRESS", "CLOSED"]
Priority = Literal["low", "medium", "high"]
Title = Annotated[str, StringConstraints(strip_whitespace=True, min_length=3, max_length=120)]
Description = Annotated[str, StringConstraints(max_length=2000)]
CommentText = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, max_length=1000)
]
# Верхня межа: найбільше ціле, яке приймає SQLite.
UserId = Annotated[int, Field(ge=1, le=2**63 - 1)]


class Input(BaseModel):
    """Спільні правила входу D-15 і D-16: без зайвих полів і приведення типів."""

    model_config = ConfigDict(extra="forbid", strict=True)


class IssueCreate(Input):
    title: Title
    description: Description = ""
    priority: Priority = "medium"


def _forbid_null(value: object) -> object:
    """P-03: явний null для title, description, priority є некоректним входом."""
    if value is None:
        raise ValueError("null не дозволено для цього поля")
    return value


class IssueUpdate(Input):
    """PATCH /issues/{id}: змінюються лише передані поля (P-01, model_fields_set)."""

    title: Annotated[Title | None, BeforeValidator(_forbid_null)] = None
    description: Annotated[Description | None, BeforeValidator(_forbid_null)] = None
    priority: Annotated[Priority | None, BeforeValidator(_forbid_null)] = None
    assignee_id: UserId | None = None

    @model_validator(mode="after")
    def _require_any_field(self) -> "IssueUpdate":
        if not self.model_fields_set:
            raise ValueError("Потрібно хоча б одне поле для зміни")
        return self


class StatusUpdate(Input):
    status: Status


class CommentCreate(Input):
    author_id: UserId
    text: CommentText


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


class CommentOut(BaseModel):
    id: int
    issue_id: int
    author_id: int
    text: str
    created_at: str


class TriageOut(BaseModel):
    """Відповідь POST /issues/{id}/triage; поля заповнює застосунок, а не провайдер."""

    issue_id: int
    suggestion: Suggestion
    source: Literal["llm", "mock", "rule_based"]
    fallback_used: bool
    error_code: Literal["timeout", "invalid_output", "unavailable", "disabled"] | None
    needs_review: Literal[True] = True
    retrieved_card_ids: list[str]
    latency_ms: float = Field(ge=0)
