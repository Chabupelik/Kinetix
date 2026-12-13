from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

from app.schemas.common import FormattedNumber


class QueueingRequest(BaseModel):
    """Input payload for Markovian queueing system (СМО) solver."""

    channels: int = Field(ge=1, le=50)
    arrival_rate: float = Field(gt=0)
    service_time: float | None = Field(default=None, gt=0)
    service_rate: float | None = Field(default=None, gt=0)
    queue_limit: int | None = Field(default=0, ge=0, le=50)


class QueueingStep(BaseModel):
    """Single derivation step with LaTeX formula."""

    title: str
    description: str
    formula_latex: str
    result_text: str


class QueueingStateProbability(BaseModel):
    """Steady-state probability for k customers in the system."""

    state: int
    label: str
    probability: FormattedNumber
    percent: float


class QueueingControlAnswer(BaseModel):
    """Answer to one of the standard control questions."""

    number: int
    question: str
    symbol: str
    value: FormattedNumber
    explanation: str


class QueueingSolution(BaseModel):
    """Complete Erlang queueing model solution."""

    model_type: Literal["M/M/n/0", "M/M/n/m", "M/M/n/inf"]
    model_title: str
    channels: int
    queue_limit: int | None
    arrival_rate: FormattedNumber
    service_time: FormattedNumber
    service_rate: FormattedNumber
    load_factor: FormattedNumber
    channel_load: FormattedNumber
    idle_probability: FormattedNumber
    refusal_probability: FormattedNumber
    relative_throughput: FormattedNumber
    absolute_throughput: FormattedNumber
    avg_busy_channels: FormattedNumber
    channel_utilization: FormattedNumber
    queue_probability: FormattedNumber | None = None
    avg_queue_length: FormattedNumber | None = None
    avg_queue_time: FormattedNumber | None = None
    avg_system_length: FormattedNumber | None = None
    avg_system_time: FormattedNumber | None = None
    state_probabilities: list[QueueingStateProbability]
    steps: list[QueueingStep]
    control_questions: list[QueueingControlAnswer]
    summary_latex: str
