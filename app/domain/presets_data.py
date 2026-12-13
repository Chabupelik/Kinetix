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
        objective=[6, 5, 4],
        constraints=[
            LinearConstraint(coeffs=[2, 1, 1], sign="<=", rhs=180),
            LinearConstraint(coeffs=[1, 3, 2], sign="<=", rhs=300),
            LinearConstraint(coeffs=[2, 1, 2], sign="<=", rhs=240),
        ],
        variable_names=["x_1", "x_2", "x_3"],
    )

    # 12-variable LP equivalent of Variant 6 transportation problem (dropping B4 redundant eq)
    transport_lp_v6 = SimplexRequest(
        sense="min",
        objective=[5, 8, 7, 4, 6, 6, 5, 2, 3, 4, 8, 3],
        constraints=[
            LinearConstraint(
                coeffs=[1, 1, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0], sign="=", rhs=60
            ),
            LinearConstraint(
                coeffs=[0, 0, 0, 0, 1, 1, 1, 1, 0, 0, 0, 0], sign="=", rhs=20
            ),
            LinearConstraint(
                coeffs=[0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1], sign="=", rhs=20
            ),
            LinearConstraint(
                coeffs=[1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0], sign="=", rhs=20
            ),
            LinearConstraint(
                coeffs=[0, 1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0], sign="=", rhs=10
            ),
            LinearConstraint(
                coeffs=[0, 0, 1, 0, 0, 0, 1, 0, 0, 0, 1, 0], sign="=", rhs=30
            ),
        ],
        variable_names=[
            "x_{11}",
            "x_{12}",
            "x_{13}",
            "x_{14}",
            "x_{21}",
            "x_{22}",
            "x_{23}",
            "x_{24}",
            "x_{31}",
            "x_{32}",
            "x_{33}",
            "x_{34}",
        ],
    )

    graphical_v6 = GraphicalRequest(
        sense="max",
        c1=4,
        c2=3,
        constraints=[
            GraphicalConstraint(a1=2, a2=1, sign="<=", rhs=10, label="I"),
            GraphicalConstraint(a1=1, a2=1, sign="<=", rhs=7, label="II"),
            GraphicalConstraint(a1=1, a2=2, sign="<=", rhs=12, label="III"),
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

    queueing_v2 = QueueingRequest(
        channels=4,
        arrival_rate=5,
        service_time=1,
        queue_limit=0,
    )

    queueing_task1 = QueueingRequest(
        channels=1,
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
                title="Вариант №6 (Задача ЛП)",
                subtitle="max F = 6x₁ + 5x₂ + 4x₃ при 3 ограничениях",
                description=(
                    "Классическая задача линейного программирования. "
                    "Оптимум: x* = (48, 84, 0), F* = 708."
                ),
                payload=simplex_v6,
            ),
            NamedPresetSimplex(
                id="variant_6_transport_lp",
                title="ТЗ Вариант №6 (через симплекс)",
                subtitle="12 переменных x₁₁..x₃₄, min F, 6 независимых равенств",
                description=(
                    "Эквивалентная постановка транспортной задачи Варианта №6 "
                    "в каноническом виде для проверки симплекс-методом (F* = 450)."
                ),
                payload=transport_lp_v6,
            ),
        ],
        graphical=[
            NamedPresetGraphical(
                id="variant_6_graphical",
                title="Вариант №6 (2D ЛП)",
                subtitle="max F = 4x₁ + 3x₂ при 3 ограничениях",
                description=(
                    "Двумерная задача линейного программирования с выпуклым "
                    "пятиугольником ОДР. Оптимум: C(3, 4), F* = 24."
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
            NamedPresetQueueing(
                id="variant_2_azs",
                title="Вариант №2 (АЗС, λ = 5)",
                subtitle="M/M/4/0 — 4 колонки, Tобс = 1 мин, с отказами",
                description=(
                    "Задание 2, Вариант 2: на АЗС 4 колонки, λ = 5 авт/мин, "
                    "Tобс = 1 мин, СМО с отказами."
                ),
                payload=queueing_v2,
            ),
            NamedPresetQueueing(
                id="task_1_single",
                title="Задание 1 (Одноканальная СМО)",
                subtitle="M/M/1/0 — 1 канал, λ = 3, Tобс = 1, с отказами",
                description=(
                    "Задание 1: расчёт одноканальной системы массового обслуживания "
                    "с отказами (n = 1, m = 0)."
                ),
                payload=queueing_task1,
            ),
        ],
    )
