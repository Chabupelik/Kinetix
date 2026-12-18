from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

from app.schemas.common import FormattedNumber


class GraphicalConstraint(BaseModel):

    a1: float
    a2: float
    sign: Literal["<=", ">=", "="] = "<="
    rhs: float
    label: str | None = None


class GraphicalRequest(BaseModel):

    sense: Literal["max", "min"] = "max"
    c1: float
    c2: float
    constraints: list[GraphicalConstraint] = Field(min_length=1, max_length=20)
    non_negative_x1: bool = True
    non_negative_x2: bool = True


class GraphicalLineInfo(BaseModel):

    index: int
    label: str
    equation_latex: str
    intercepts_text: str
    segment: tuple[tuple[float, float], tuple[float, float]] | None = None


class GraphicalVertex(BaseModel):

    label: str
    x1: FormattedNumber
    x2: FormattedNumber
    objective_value: FormattedNumber
    is_optimal: bool = False


class GraphicalStep(BaseModel):

    title: str
    description: str
    latex: list[str] = Field(default_factory=list)


class GraphicalPlotData(BaseModel):

    x_min: float
    x_max: float
    y_min: float
    y_max: float
    lines: list[GraphicalLineInfo]
    feasible_polygon: list[tuple[float, float]]
    vertices: list[GraphicalVertex]
    gradient_vector: tuple[float, float]
    optimal_level_line: tuple[tuple[float, float], tuple[float, float]] | None = None
    optimal_edge: tuple[tuple[float, float], tuple[float, float]] | None = None


class GraphicalSolution(BaseModel):

    status: Literal["optimal", "unbounded", "infeasible"]
    sense: Literal["max", "min"]
    is_bounded_region: bool
    multiple_optima: bool
    objective_latex: str
    steps: list[GraphicalStep]
    plot: GraphicalPlotData
    optimal_point: tuple[FormattedNumber, FormattedNumber] | None = None
    optimal_value: FormattedNumber | None = None
    summary: str
    summary_latex: str
