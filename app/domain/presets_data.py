from __future__ import annotations

from app.schemas.graphical import GraphicalConstraint, GraphicalRequest
from app.schemas.presets import (
    NamedPresetGraphical,
    NamedPresetQueueing,
    NamedPresetSimplex,
    NamedPresetTransportation,
    PresetsBundle,
)
from app.schemas.queueing import QueueingRequest
from app.schemas.simplex import LinearConstraint, SimplexRequest
from app.schemas.transportation import TransportationRequest


def get_presets_bundle() -> PresetsBundle:
    """Return all built-in textbook presets from the methodological manual."""
    transport_v6 = TransportationRequest(
        supplies=[60, 20, 20],
        demands=[20, 10, 30, 40],
        costs=[
            [5, 8, 7, 4],
            [6, 6, 5, 2],
            [3, 4, 8, 3],
        ],
        initial_method="least_cost",
        supplier_labels=["A1", "A2", "A3"],
        consumer_labels=["B1", "B2", "B3", "B4"],
    )

    simplex_v6 = SimplexRequest(
        sense="max",
        objective=[2, 3, 2],
        constraints=[
            LinearConstraint(coeffs=[-3, 1, 1], sign="<=", rhs=1),
            LinearConstraint(coeffs=[-1, -2, 2], sign="<=", rhs=7),
            LinearConstraint(coeffs=[1, -3, 1], sign="<=", rhs=1),
        ],
        variable_names=["x_1", "x_2", "x_3"],
    )

    graphical_v6 = GraphicalRequest(
        sense="min",
        c1=1,
        c2=-4,
        constraints=[
            GraphicalConstraint(a1=3, a2=5, sign=">=", rhs=8, label="I"),
            GraphicalConstraint(a1=-3, a2=10, sign="<=", rhs=16, label="II"),
        ],
        non_negative_x1=True,
        non_negative_x2=True,
    )

    queueing_v1 = QueueingRequest(
        channels=4,
        arrival_rate=3,
        service_time=1,
        queue_limit=0,
    )

    return PresetsBundle(
        transportation=[
            NamedPresetTransportation(
                id="variant_6",
                title="Вариант №6 (стр. 26)",
                subtitle="Закрытая транспортная задача 3×4, Σ = 100",
                description=(
                    "Поставщики A1–A3 с запасами [60, 20, 20], потребители B1–B4 "
                    "с потребностями [20, 10, 30, 40]. Оптимальная стоимость F* = 450."
                ),
                payload=transport_v6,
            )
        ],
        simplex=[
            NamedPresetSimplex(
                id="variant_6_lp",
                title="Вариант №6 (Симплекс-метод)",
                subtitle="Z_max = 2x₁ + 3x₂ + 2x₃ при 3 ограничениях ≤",
                description=(
                    "Задача линейного программирования (Вариант №6): "
                    "на 2-й симплексной таблице определяется неограниченность целевой функции сверху (Z → +∞)."
                ),
                payload=simplex_v6,
            ),
        ],
        graphical=[
            NamedPresetGraphical(
                id="variant_6_graphical",
                title="Вариант №6 (стр. 9, Графический метод)",
                subtitle="min F = x₁ − 4x₂ при 3x₁ + 5x₂ ≥ 8, −3x₁ + 10x₂ ≤ 16",
                description=(
                    "Задача со стр. 9 (Вариант №6): ОДР не ограничена с вершинами "
                    "A(0; 8/5) и B(8/3; 0), вдоль луча (10; 3) функция F → −∞."
                ),
                payload=graphical_v6,
            )
        ],
        queueing=[
            NamedPresetQueueing(
                id="variant_1_azs",
                title="Вариант №1 (АЗС, λ = 3)",
                subtitle="M/M/4/0 — 4 колонки, Tобс = 1 мин, с отказами",
                description=(
                    "Задание 2, Вариант 1: на АЗС 4 колонки, λ = 3 авт/мин, "
                    "Tобс = 1 мин, очередь отсутствует (отказ при занятости всех колонок)."
                ),
                payload=queueing_v1,
            ),
        ],
    )
