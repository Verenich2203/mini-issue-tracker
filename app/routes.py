"""HTTP-маршрути за docs/api-contract.md."""

from typing import Annotated

from fastapi import APIRouter, Depends, FastAPI, Path, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.schemas import IssueCreate, IssueOut, UserOut
from app.services import IssueNotFound, IssueService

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
def list_issues(service: Service) -> list[IssueOut]:
    return service.list_issues()


@router.get("/issues/{issue_id}")
def get_issue(issue_id: IssueId, service: Service) -> IssueOut:
    return service.get_issue(issue_id)
