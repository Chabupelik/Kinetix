from __future__ import annotations


class DomainError(Exception):

    def __init__(self, message: str, details: list[str] | None = None) -> None:
        super().__init__(message)
        self.message = message
        self.details = details


class SolverValidationError(DomainError):
    pass
