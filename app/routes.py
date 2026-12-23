"""HTTP-маршрути за docs/api-contract.md."""

from typing import Annotated

from fastapi import APIRouter, Depends, Request

from app.schemas import UserOut
from app.services import IssueService

router = APIRouter()


def get_service(request: Request) -> IssueService:
    return request.app.state.service


Service = Annotated[IssueService, Depends(get_service)]


@router.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@router.get("/users")
def list_users(service: Service) -> list[UserOut]:
    return service.list_users()
