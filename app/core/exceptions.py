from __future__ import annotations


class DomainError(Exception):
    """Base exception for domain and mathematical validation errors."""

    def __init__(self, message: str, details: list[str] | None = None) -> None:
        super().__init__(message)
        self.message = message
        self.details = details


class SolverValidationError(DomainError):
    """Raised when solver input data violates mathematical constraints."""
