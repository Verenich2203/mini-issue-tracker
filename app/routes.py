"""HTTP-маршрути за docs/api-contract.md."""

from typing import Annotated

from fastapi import APIRouter, Depends, FastAPI, Path, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.schemas import (
    CommentCreate,
    CommentOut,
    IssueCreate,
    IssueOut,
    IssueUpdate,
    Priority,
    Status,
    StatusUpdate,
    TriageOut,
    UserOut,
)
from app.services import Conflict, IssueNotFound, IssueService, UnknownUser

router = APIRouter()


def get_service(request: Request) -> IssueService:
    return request.app.state.service


Service = Annotated[IssueService, Depends(get_service)]
IssueId = Annotated[int, Path(ge=1, le=2**63 - 1)]


def add_error_handlers(app: FastAPI) -> None:
    @app.exception_handler(RequestValidationError)
    def invalid_request(_: Request, exc: RequestValidationError) -> JSONResponse:
        # Лише місце, текст і код: вхідні дані клієнта у відповідь не повертаємо.
        detail = [{key: error[key] for key in ("loc", "msg", "type")} for error in exc.errors()]
        return JSONResponse(status_code=422, content={"detail": detail})

    @app.exception_handler(IssueNotFound)
    def issue_not_found(_: Request, exc: IssueNotFound) -> JSONResponse:
        return JSONResponse(status_code=404, content={"detail": str(exc)})

    @app.exception_handler(Conflict)
    def conflict(_: Request, exc: Conflict) -> JSONResponse:
        return JSONResponse(status_code=409, content={"detail": str(exc)})

    @app.exception_handler(UnknownUser)
    def unknown_user(_: Request, exc: UnknownUser) -> JSONResponse:
        detail = [{"loc": ["body", exc.field], "msg": str(exc), "type": "unknown_user"}]
        return JSONResponse(status_code=422, content={"detail": detail})


@router.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@router.get("/users")
def list_users(service: Service) -> list[UserOut]:
    return service.list_users()


@router.post("/issues", status_code=201)
def create_issue(body: IssueCreate, service: Service) -> IssueOut:
    return service.create_issue(body.title, body.description, body.priority)


@router.get("/issues")
def list_issues(
    service: Service, status: Status | None = None, priority: Priority | None = None
) -> list[IssueOut]:
    return service.list_issues(status, priority)


@router.get("/issues/{issue_id}")
def get_issue(issue_id: IssueId, service: Service) -> IssueOut:
    return service.get_issue(issue_id)


@router.patch("/issues/{issue_id}")
def update_issue(issue_id: IssueId, body: IssueUpdate, service: Service) -> IssueOut:
    return service.update_issue(issue_id, body.model_dump(exclude_unset=True))


@router.patch("/issues/{issue_id}/status")
def update_status(issue_id: IssueId, body: StatusUpdate, service: Service) -> IssueOut:
    return service.update_status(issue_id, body.status)


@router.post("/issues/{issue_id}/comments", status_code=201)
def add_comment(issue_id: IssueId, body: CommentCreate, service: Service) -> CommentOut:
    return service.add_comment(issue_id, body.author_id, body.text)


@router.get("/issues/{issue_id}/comments")
def list_comments(issue_id: IssueId, service: Service) -> list[CommentOut]:
    return service.list_comments(issue_id)


@router.post("/issues/{issue_id}/triage")
def suggest_triage(issue_id: IssueId, service: Service) -> TriageOut:
    run = service.suggest_triage(issue_id)
    return TriageOut(
        issue_id=issue_id,
        suggestion=run.suggestion,
        source=run.source,
        fallback_used=run.error_code is not None,
        error_code=run.error_code,
        retrieved_card_ids=run.retrieved_card_ids,
        latency_ms=run.latency_ms,
    )
