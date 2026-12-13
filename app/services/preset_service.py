from __future__ import annotations

from app.core.exceptions import SolverValidationError
from app.domain.presets_data import get_presets_bundle
from app.schemas.presets import PresetsBundle
from app.schemas.simplex import LinearConstraint, SimplexRequest
from app.schemas.transportation import TransportationRequest


def get_presets() -> PresetsBundle:
    """Return built-in textbook presets for all four methods."""
    return get_presets_bundle()


def transportation_to_simplex(req: TransportationRequest) -> SimplexRequest:
    """Convert a transportation problem into an equivalent canonical SimplexRequest."""
    m = len(req.supplies)
    n = len(req.demands)
    if len(req.costs) != m or any(len(row) != n for row in req.costs):
        raise SolverValidationError(
            "Размерность матрицы тарифов должна совпадать с числом поставщиков и потребителей."
        )
    if any(s <= 0 for s in req.supplies) or any(d <= 0 for d in req.demands):
        raise SolverValidationError(
            "Запасы и потребности должны быть строго положительными."
        )
    if any(c < 0 for row in req.costs for c in row):
        raise SolverValidationError("Тарифы перевозок не могут быть отрицательными.")

    supplies = list(req.supplies)
    demands = list(req.demands)
    costs = [list(row) for row in req.costs]

    total_supply = sum(supplies)
    total_demand = sum(demands)
    if abs(total_supply - total_demand) > 1e-9:
        if total_supply > total_demand:
            demands.append(total_supply - total_demand)
            for row in costs:
                row.append(0.0)
        else:
            supplies.append(total_demand - total_supply)
            costs.append([0.0 for _ in range(len(demands))])

    bm = len(supplies)
    bn = len(demands)
    num_vars = bm * bn

    objective: list[float] = [costs[i][j] for i in range(bm) for j in range(bn)]
    var_names = [f"x_{{{i + 1}{j + 1}}}" for i in range(bm) for j in range(bn)]
    constraints: list[LinearConstraint] = []

    for i in range(bm):
        coeffs = [0.0] * num_vars
        for j in range(bn):
            coeffs[i * bn + j] = 1.0
        constraints.append(LinearConstraint(coeffs=coeffs, sign="=", rhs=supplies[i]))

    # Drop the last demand equality because sum(supplies) == sum(demands) makes it redundant
    for j in range(bn - 1):
        coeffs = [0.0] * num_vars
        for i in range(bm):
            coeffs[i * bn + j] = 1.0
        constraints.append(LinearConstraint(coeffs=coeffs, sign="=", rhs=demands[j]))

    return SimplexRequest(
        sense="min",
        objective=objective,
        constraints=constraints,
        variable_names=var_names,
    )
