from __future__ import annotations

from fastapi import APIRouter

from app.api.dependencies import SolverServiceDep
from app.schemas.common import ResponseOK
from app.schemas.graphical import GraphicalRequest, GraphicalSolution
from app.schemas.queueing import QueueingRequest, QueueingSolution
from app.schemas.simplex import SimplexRequest, SimplexSolution
from app.schemas.transportation import TransportationRequest, TransportationSolution

router = APIRouter(prefix="/solve", tags=["Solvers"])


@router.post(
    "/transportation",
    response_model=ResponseOK[TransportationSolution],
    summary="Решить транспортную задачу методом потенциалов",
)
async def solve_transportation_endpoint(
    payload: TransportationRequest,
    service: SolverServiceDep,
) -> ResponseOK[TransportationSolution]:
    return ResponseOK(data=service.solve_transportation(payload))


@router.post(
    "/transportation-as-simplex",
    response_model=ResponseOK[SimplexSolution],
    summary="Решить транспортную задачу симплекс-методом",
)
async def solve_transportation_as_simplex_endpoint(
    payload: TransportationRequest,
    service: SolverServiceDep,
) -> ResponseOK[SimplexSolution]:
    return ResponseOK(data=service.solve_transportation_via_simplex(payload))


@router.post(
    "/simplex",
    response_model=ResponseOK[SimplexSolution],
    summary="Решить задачу ЛП симплекс-методом",
)
async def solve_simplex_endpoint(
    payload: SimplexRequest,
    service: SolverServiceDep,
) -> ResponseOK[SimplexSolution]:
    return ResponseOK(data=service.solve_simplex(payload))


@router.post(
    "/graphical",
    response_model=ResponseOK[GraphicalSolution],
    summary="Решить двумерную задачу ЛП графическим методом",
)
async def solve_graphical_endpoint(
    payload: GraphicalRequest,
    service: SolverServiceDep,
) -> ResponseOK[GraphicalSolution]:
    return ResponseOK(data=service.solve_graphical(payload))


@router.post(
    "/queueing",
    response_model=ResponseOK[QueueingSolution],
    summary="Рассчитать систему массового обслуживания (СМО)",
)
async def solve_queueing_endpoint(
    payload: QueueingRequest,
    service: SolverServiceDep,
) -> ResponseOK[QueueingSolution]:
    return ResponseOK(data=service.solve_queueing(payload))
