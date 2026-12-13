from __future__ import annotations

import pytest

from app.core.exceptions import SolverValidationError
from app.domain.presets_data import get_presets_bundle
from app.domain.solvers import solve_transportation
from app.schemas.transportation import TransportationRequest


def test_variant_6_least_cost_and_northwest() -> None:
    preset = get_presets_bundle().transportation[0].payload
    sol_lc = solve_transportation(preset)
    assert sol_lc.is_balanced is True
    assert sol_lc.optimal_cost.exact == "450"
    assert sol_lc.iterations[-1].is_optimal is True

    sol_nw = solve_transportation(
        preset.model_copy(update={"initial_method": "northwest"})
    )
    assert sol_nw.optimal_cost.exact == "450"
    assert sol_nw.iterations[-1].is_optimal is True


def test_open_problem_supply_exceeds_demand() -> None:
    req = TransportationRequest(
        supplies=[50, 40],
        demands=[30, 35],
        costs=[[2, 3], [4, 1]],
        initial_method="least_cost",
    )
    sol = solve_transportation(req)
    assert sol.is_balanced is False
    assert len(sol.consumer_labels) == 3
    assert "фикт." in sol.consumer_labels[-1]
    assert sol.iterations[-1].is_optimal is True


def test_open_problem_demand_exceeds_supply() -> None:
    req = TransportationRequest(
        supplies=[20, 30],
        demands=[25, 35],
        costs=[[5, 2], [3, 6]],
        initial_method="northwest",
    )
    sol = solve_transportation(req)
    assert sol.is_balanced is False
    assert len(sol.supplier_labels) == 3
    assert "фикт." in sol.supplier_labels[-1]
    assert sol.iterations[-1].is_optimal is True


def test_degeneracy_is_resolved_cleanly() -> None:
    # Balanced 2x2 with equal row/col sums triggers degeneracy on initial step
    req_nw = TransportationRequest(
        supplies=[20, 30],
        demands=[20, 30],
        costs=[[4, 1], [2, 5]],
        initial_method="northwest",
    )
    sol_nw = solve_transportation(req_nw)
    assert any(
        cell.is_degenerate_zero for row in sol_nw.iterations[0].cells for cell in row
    )
    assert sol_nw.optimal_cost.exact == "110"

    # Least-cost on [20,30]/[20,30] fills (0,0)=20 then (1,1)=30 (< m+n-1 = 3)
    req_lc = TransportationRequest(
        supplies=[20, 30],
        demands=[20, 30],
        costs=[[1, 4], [5, 2]],
        initial_method="least_cost",
    )
    sol_lc = solve_transportation(req_lc)
    assert any(
        cell.is_degenerate_zero for row in sol_lc.iterations[0].cells for cell in row
    )
    assert sol_lc.optimal_cost.exact == "80"


def test_transportation_validation_errors() -> None:
    with pytest.raises(SolverValidationError):
        solve_transportation(
            TransportationRequest(
                supplies=[10, 20],
                demands=[15, 15],
                costs=[[1, 2, 3], [4, 5, 6]],
            )
        )
    with pytest.raises(SolverValidationError):
        solve_transportation(
            TransportationRequest(
                supplies=[10, 0],
                demands=[5, 5],
                costs=[[1, 2], [3, 4]],
            )
        )
