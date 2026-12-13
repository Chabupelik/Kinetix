from __future__ import annotations

from app.domain.presets_data import get_presets_bundle
from app.domain.solvers import solve_graphical
from app.schemas.graphical import GraphicalConstraint, GraphicalRequest


def test_variant_6_graphical_preset() -> None:
    preset = get_presets_bundle().graphical[0].payload
    sol = solve_graphical(preset)
    assert sol.status == "unbounded"
    assert sol.is_bounded_region is False
    assert [(v.x1.exact, v.x2.exact) for v in sol.plot.vertices] == [
        ("0", "8/5"),
        ("8/3", "0"),
    ]


def test_bounded_polygon_max_optimum() -> None:
    req = GraphicalRequest(
        sense="max",
        c1=4,
        c2=3,
        constraints=[
            GraphicalConstraint(a1=2, a2=1, sign="<=", rhs=10, label="I"),
            GraphicalConstraint(a1=1, a2=1, sign="<=", rhs=7, label="II"),
            GraphicalConstraint(a1=1, a2=2, sign="<=", rhs=12, label="III"),
        ],
    )
    sol = solve_graphical(req)
    assert sol.status == "optimal"
    assert sol.is_bounded_region is True
    assert sol.multiple_optima is False
    assert sol.optimal_point is not None
    assert sol.optimal_point[0].exact == "3"
    assert sol.optimal_point[1].exact == "4"
    assert sol.optimal_value is not None
    assert sol.optimal_value.exact == "24"
    assert len(sol.plot.vertices) == 5


def test_graphical_min_unbounded_region_finite_optimum() -> None:
    req = GraphicalRequest(
        sense="min",
        c1=3,
        c2=2,
        constraints=[
            GraphicalConstraint(a1=1, a2=1, sign=">=", rhs=4),
            GraphicalConstraint(a1=2, a2=1, sign=">=", rhs=6),
        ],
    )
    sol = solve_graphical(req)
    assert sol.status == "optimal"
    assert sol.is_bounded_region is False
    assert sol.optimal_value is not None
    assert sol.optimal_value.exact == "10"


def test_graphical_unbounded_objective() -> None:
    req = GraphicalRequest(
        sense="max",
        c1=1,
        c2=1,
        constraints=[
            GraphicalConstraint(a1=1, a2=-1, sign="<=", rhs=2),
            GraphicalConstraint(a1=-1, a2=1, sign="<=", rhs=2),
        ],
    )
    sol = solve_graphical(req)
    assert sol.status == "unbounded"


def test_graphical_infeasible() -> None:
    req = GraphicalRequest(
        sense="max",
        c1=1,
        c2=1,
        constraints=[
            GraphicalConstraint(a1=1, a2=1, sign="<=", rhs=1),
            GraphicalConstraint(a1=1, a2=1, sign=">=", rhs=5),
        ],
    )
    sol = solve_graphical(req)
    assert sol.status == "infeasible"


def test_graphical_alternative_optima() -> None:
    req = GraphicalRequest(
        sense="max",
        c1=2,
        c2=2,
        constraints=[
            GraphicalConstraint(a1=1, a2=1, sign="<=", rhs=4),
            GraphicalConstraint(a1=1, a2=0, sign="<=", rhs=3),
            GraphicalConstraint(a1=0, a2=1, sign="<=", rhs=3),
        ],
    )
    sol = solve_graphical(req)
    assert sol.status == "optimal"
    assert sol.multiple_optima is True
    assert sol.optimal_value is not None
    assert sol.optimal_value.exact == "8"
