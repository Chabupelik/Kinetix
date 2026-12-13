from __future__ import annotations

from app.domain.solvers import (
    solve_graphical,
    solve_queueing,
    solve_simplex,
    solve_transportation,
)
from app.schemas.graphical import GraphicalRequest, GraphicalSolution
from app.schemas.queueing import QueueingRequest, QueueingSolution
from app.schemas.simplex import SimplexRequest, SimplexSolution
from app.schemas.transportation import TransportationRequest, TransportationSolution
from app.services.preset_service import transportation_to_simplex


class SolverService:
    """Application service orchestrating the four mathematical solvers."""

    def solve_transportation(
        self, req: TransportationRequest
    ) -> TransportationSolution:
        return solve_transportation(req)

    def solve_simplex(self, req: SimplexRequest) -> SimplexSolution:
        return solve_simplex(req)

    def solve_graphical(self, req: GraphicalRequest) -> GraphicalSolution:
        return solve_graphical(req)

    def solve_queueing(self, req: QueueingRequest) -> QueueingSolution:
        return solve_queueing(req)

    def solve_transportation_via_simplex(
        self, req: TransportationRequest
    ) -> SimplexSolution:
        lp_req = transportation_to_simplex(req)
        return solve_simplex(lp_req)
