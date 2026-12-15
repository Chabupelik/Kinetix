from __future__ import annotations

from app.domain.presets_data import get_presets_bundle
from app.domain.solvers import solve_simplex
from app.schemas.simplex import LinearConstraint, SimplexRequest
from app.services.preset_service import transportation_to_simplex


def test_variant_6_lp_preset() -> None:
    preset = get_presets_bundle().simplex[0].payload
    sol = solve_simplex(preset)
    assert sol.status == "unbounded"
    assert sol.sense == "max"
    assert len(sol.tableaux) == 2


def test_standard_lp_max_optimum() -> None:
    req = SimplexRequest(
        sense="max",
        objective=[6, 5, 4],
        constraints=[
            LinearConstraint(coeffs=[2, 1, 1], sign="<=", rhs=180),
            LinearConstraint(coeffs=[1, 3, 2], sign="<=", rhs=300),
            LinearConstraint(coeffs=[2, 1, 2], sign="<=", rhs=240),
        ],
    )
    sol = solve_simplex(req)
    assert sol.status == "optimal"
    assert sol.optimal_value is not None
    assert sol.optimal_value.exact == "708"
    assert sol.solution_vector is not None
    assert [v.exact for v in sol.solution_vector] == ["48", "84", "0"]


def test_variant_6_transportation_via_simplex() -> None:
    tr_preset = get_presets_bundle().transportation[0].payload
    sol = solve_simplex(transportation_to_simplex(tr_preset))
    assert sol.status == "optimal"
    assert sol.optimal_value is not None
    assert sol.optimal_value.exact == "450"


def test_two_phase_min_with_mixed_constraints() -> None:
    req = SimplexRequest(
        sense="min",
        objective=[2, 3],
        constraints=[
            LinearConstraint(coeffs=[1, 1], sign=">=", rhs=4),
            LinearConstraint(coeffs=[1, 2], sign="=", rhs=6),
        ],
    )
    sol = solve_simplex(req)
    assert sol.status == "optimal"
    assert sol.optimal_value is not None
    assert sol.optimal_value.exact == "10"


def test_simplex_infeasible() -> None:
    req = SimplexRequest(
        sense="max",
        objective=[1, 1],
        constraints=[
            LinearConstraint(coeffs=[1, 1], sign="<=", rhs=2),
            LinearConstraint(coeffs=[1, 1], sign=">=", rhs=5),
        ],
    )
    sol = solve_simplex(req)
    assert sol.status == "infeasible"


def test_simplex_unbounded() -> None:
    req = SimplexRequest(
        sense="max",
        objective=[2, 1],
        constraints=[
            LinearConstraint(coeffs=[1, -1], sign="<=", rhs=4),
            LinearConstraint(coeffs=[-1, 1], sign="<=", rhs=4),
        ],
    )
    sol = solve_simplex(req)
    assert sol.status == "unbounded"
