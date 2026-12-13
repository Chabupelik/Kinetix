from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

from app.schemas.common import FormattedNumber


class TransportationRequest(BaseModel):
    """Input payload for the transportation problem (method of potentials)."""

    supplies: list[float] = Field(min_length=2, max_length=12)
    demands: list[float] = Field(min_length=2, max_length=12)
    costs: list[list[float]] = Field(min_length=2, max_length=12)
    initial_method: Literal["least_cost", "northwest"] = "least_cost"
    supplier_labels: list[str] | None = None
    consumer_labels: list[str] | None = None


class TransportationCellInfo(BaseModel):
    """Cell state within a transportation iteration matrix."""

    row: int
    col: int
    cost: FormattedNumber
    allocation: FormattedNumber | None = None
    is_basic: bool = False
    is_degenerate_zero: bool = False
    delta: FormattedNumber | None = None
    cycle_sign: Literal["+", "-"] | None = None
    is_entering: bool = False
    is_leaving: bool = False


class TransportationIteration(BaseModel):
    """Snapshot of one step or iteration in the potential method."""

    step_index: int
    title: str
    description: str
    total_cost: FormattedNumber
    u_potentials: list[FormattedNumber | None]
    v_potentials: list[FormattedNumber | None]
    equations_latex: list[str]
    cells: list[list[TransportationCellInfo]]
    entering_cell: tuple[int, int] | None = None
    leaving_cell: tuple[int, int] | None = None
    theta: FormattedNumber | None = None
    cycle: list[tuple[int, int, Literal["+", "-"]]] = Field(default_factory=list)
    is_optimal: bool = False
    degeneracy_resolved: bool = False
    degeneracy_note: str | None = None


class TransportationSolution(BaseModel):
    """Complete step-by-step solution of a transportation problem."""

    is_balanced: bool
    balance_note: str
    initial_method: Literal["least_cost", "northwest"]
    supplier_labels: list[str]
    consumer_labels: list[str]
    balanced_supplies: list[FormattedNumber]
    balanced_demands: list[FormattedNumber]
    initial_allocation_log: list[str]
    iterations: list[TransportationIteration]
    optimal_cost: FormattedNumber
    optimal_plan: list[list[FormattedNumber]]
    has_alternative_optima: bool
    summary_latex: str
    notes: list[str] = Field(default_factory=list)
