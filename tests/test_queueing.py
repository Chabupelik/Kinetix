from __future__ import annotations

import pytest

from app.core.exceptions import SolverValidationError
from app.domain.presets_data import get_presets_bundle
from app.domain.solvers import solve_queueing
from app.schemas.queueing import QueueingRequest


def test_variant_1_azs_exact_fractions() -> None:
    preset = get_presets_bundle().queueing[0].payload
    sol = solve_queueing(preset)
    assert sol.model_type == "M/M/n/0"
    assert "M/M/4/0" in sol.model_title
    assert sol.idle_probability.exact == "8/131"
    assert sol.refusal_probability.exact == "27/131"
    assert sol.relative_throughput.exact == "104/131"
    assert sol.absolute_throughput.exact == "312/131"
    assert sol.avg_busy_channels.exact == "312/131"
    assert len(sol.control_questions) == 6


def test_variant_2_and_single_channel_models() -> None:
    sol_v2 = solve_queueing(
        QueueingRequest(channels=4, arrival_rate=5, service_time=1, queue_limit=0)
    )
    assert sol_v2.idle_probability.exact == "8/523"
    assert sol_v2.refusal_probability.exact == "625/1569"

    sol_t1 = solve_queueing(
        QueueingRequest(channels=1, arrival_rate=3, service_time=1, queue_limit=0)
    )
    assert sol_t1.model_type == "M/M/n/0"
    assert "M/M/1/0" in sol_t1.model_title
    assert sol_t1.idle_probability.exact == "1/4"
    assert sol_t1.refusal_probability.exact == "3/4"


def test_finite_queue_model() -> None:
    req = QueueingRequest(channels=2, arrival_rate=2, service_time=0.5, queue_limit=2)
    sol = solve_queueing(req)
    assert sol.model_type == "M/M/n/m"
    assert "M/M/2/2" in sol.model_title
    assert sol.avg_queue_length is not None
    assert sol.avg_system_time is not None


def test_infinite_queue_stable_and_unstable() -> None:
    stable = QueueingRequest(
        channels=2, arrival_rate=1, service_time=1, queue_limit=None
    )
    sol = solve_queueing(stable)
    assert sol.model_type == "M/M/n/inf"
    assert "M/M/2/∞" in sol.model_title
    assert sol.refusal_probability.exact == "0"
    assert sol.relative_throughput.exact == "1"

    unstable = QueueingRequest(
        channels=2, arrival_rate=2, service_time=1, queue_limit=None
    )
    with pytest.raises(SolverValidationError):
        solve_queueing(unstable)
