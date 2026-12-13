from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

from app.schemas.common import FormattedNumber


class LinearConstraint(BaseModel):
    """Single linear inequality or equality constraint."""

    coeffs: list[float] = Field(min_length=1, max_length=30)
    sign: Literal["<=", ">=", "="] = "<="
    rhs: float


class SimplexRequest(BaseModel):
    """Input payload for the simplex method LP solver."""

    sense: Literal["max", "min"] = "max"
    objective: list[float] = Field(min_length=2, max_length=30)
    constraints: list[LinearConstraint] = Field(min_length=1, max_length=30)
    variable_names: list[str] | None = None


class SimplexTableau(BaseModel):
    """Snapshot of a single simplex tableau."""

    iteration: int
    phase: int
    title: str
    var_names: list[str]
    basis_indices: list[int]
    basis_names: list[str]
    c_b: list[FormattedNumber]
    c_j: list[FormattedNumber]
    rows: list[list[FormattedNumber]]
    rhs: list[FormattedNumber]
    deltas: list[FormattedNumber]
    ratios: list[FormattedNumber | None]
    objective_value: FormattedNumber
    pivot_row: int | None = None
    pivot_col: int | None = None
    pivot_element: FormattedNumber | None = None
    explanation: str


class SimplexSolution(BaseModel):
    """Complete step-by-step solution of an LP via the simplex method."""

    status: Literal["optimal", "unbounded", "infeasible"]
    sense: Literal["max", "min"]
    original_var_names: list[str]
    canonical_description: list[str]
    canonical_latex: list[str]
    tableaux: list[SimplexTableau]
    solution_vector: list[FormattedNumber] | None = None
    optimal_value: FormattedNumber | None = None
    summary: str
    summary_latex: str
