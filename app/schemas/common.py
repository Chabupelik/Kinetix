from __future__ import annotations

from typing import Generic, TypeVar

from pydantic import BaseModel

T = TypeVar("T")


class ResponseOK(BaseModel, Generic[T]):
    """Standard API success envelope."""

    status: str = "ok"
    data: T


class ResponseError(BaseModel):
    """Standard API error envelope."""

    status: str = "error"
    message: str
    details: list[str] | None = None


class FormattedNumber(BaseModel):
    """Exact rational representation paired with float value and LaTeX."""

    exact: str
    value: float
    latex: str
