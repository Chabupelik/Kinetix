from __future__ import annotations

from typing import Annotated

from fastapi import Depends, Request

from app.services.solver_service import SolverService


def get_solver_service() -> SolverService:
    """Provide a SolverService instance per request."""
    return SolverService()


SolverServiceDep = Annotated[SolverService, Depends(get_solver_service)]


def get_client_ip(request: Request) -> str:
    """Extract caller IP honoring proxy headers."""
    forwarded = request.headers.get("X-Forwarded-For")
    if forwarded:
        return forwarded.split(",")[0].strip()
    real_ip = request.headers.get("X-Real-IP")
    if real_ip:
        return real_ip.strip()
    return request.client.host if request.client else "unknown"
