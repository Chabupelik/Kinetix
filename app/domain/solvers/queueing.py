from __future__ import annotations

import math
from fractions import Fraction
from typing import Literal

from app.core.exceptions import SolverValidationError
from app.domain.formatting import (
    format_fraction,
    fraction_to_latex,
    make_formatted_number,
    to_fraction,
)
from app.schemas.queueing import (
    QueueingControlAnswer,
    QueueingRequest,
    QueueingSolution,
    QueueingStateProbability,
    QueueingStep,
)


def _state_label(k: int, n: int) -> str:
    if k == 0:
        return "S_0 (все каналы свободны)"
    if k < n:
        return f"S_{k} (занято {k} из {n})"
    if k == n:
        return f"S_{k} (все {n} к. заняты)"
    return f"S_{k} (все к. заняты, в очереди {k - n})"


def solve_queueing(req: QueueingRequest) -> QueueingSolution:
    """Solve an M/M/n/0, M/M/n/m, or M/M/n/inf queueing system with exact Erlang formulas."""
    n = req.channels
    lam = to_fraction(req.arrival_rate)

    if req.service_time is not None:
        t_serv = to_fraction(req.service_time)
        mu = Fraction(1, 1) / t_serv
    elif req.service_rate is not None:
        mu = to_fraction(req.service_rate)
        t_serv = Fraction(1, 1) / mu
    else:
        raise SolverValidationError(
            "Укажите среднее время обслуживания T_обс или интенсивность обслуживания μ."
        )

    rho = lam / mu
    chi = rho / n

    steps: list[QueueingStep] = [
        QueueingStep(
            title="Шаг 1. Интенсивность обслуживания и приведённая нагрузка",
            description="Вычислим интенсивность обслуживания одного канала μ и коэффициент нагрузки ρ.",
            formula_latex=(
                rf"\mu = \frac{{1}}{{T_{{\text{{обс}}}}}} = \frac{{1}}{{{fraction_to_latex(t_serv)}}} "
                rf"= {fraction_to_latex(mu)},\quad "
                rf"\rho = \frac{{\lambda}}{{\mu}} = \frac{{{fraction_to_latex(lam)}}}{{{fraction_to_latex(mu)}}} "
                rf"= {fraction_to_latex(rho)}"
            ),
            result_text=f"μ = {format_fraction(mu)}, ρ = {format_fraction(rho)} (≈ {float(rho):.4f})",
        )
    ]

    model_type: Literal["M/M/n/0", "M/M/n/m", "M/M/n/inf"]
    model_title: str
    probs: list[Fraction] = []
    p_queue: Fraction | None = None
    l_queue: Fraction | None = None
    t_queue: Fraction | None = None
    l_system: Fraction | None = None
    t_system: Fraction | None = None

    if req.queue_limit == 0:
        model_type = "M/M/n/0"
        model_title = f"M/M/{n}/0 — {n}-канальная СМО с отказами"
        terms = [(rho**k) / math.factorial(k) for k in range(n + 1)]
        denom = sum(terms, Fraction(0))
        p0 = Fraction(1, 1) / denom
        probs = [t * p0 for t in terms]
        p_refusal = probs[n]
        q_rel = Fraction(1, 1) - p_refusal

        sum_tex = " + ".join(
            rf"\frac{{{fraction_to_latex(rho)}^{k}}}{{{k}!}}" if k > 0 else "1"
            for k in range(n + 1)
        )
        steps.append(
            QueueingStep(
                title="Шаг 2. Вероятность простоя системы p₀ (формула Эрланга)",
                description="Найдём финальную вероятность состояния S₀, когда все каналы свободны.",
                formula_latex=(
                    rf"p_0 = \left( {sum_tex} \right)^{{-1}} = {fraction_to_latex(p0)}"
                ),
                result_text=f"p₀ = {format_fraction(p0)} ≈ {float(p0):.6f}",
            )
        )

    elif req.queue_limit is not None and req.queue_limit > 0:
        m = req.queue_limit
        model_type = "M/M/n/m"
        model_title = (
            f"M/M/{n}/{m} — {n}-канальная СМО с ограниченной очередью (m = {m})"
        )

        service_terms = [(rho**k) / math.factorial(k) for k in range(n + 1)]
        base_n = service_terms[n]
        queue_terms = [base_n * (chi**i) for i in range(1, m + 1)]
        all_terms = [*service_terms, *queue_terms]
        denom = sum(all_terms, Fraction(0))
        p0 = Fraction(1, 1) / denom
        probs = [t * p0 for t in all_terms]
        p_refusal = probs[n + m]
        q_rel = Fraction(1, 1) - p_refusal
        p_queue = sum(probs[n + 1 :], Fraction(0))
        l_queue = sum((i * probs[n + i] for i in range(1, m + 1)), Fraction(0))
        t_queue = l_queue / lam

        steps.append(
            QueueingStep(
                title="Шаг 2. Вероятность простоя системы p₀ (ограниченная очередь)",
                description=f"Учитываем n = {n} каналов обслуживания и m = {m} мест в очереди.",
                formula_latex=(
                    rf"p_0 = \left( \sum_{{k=0}}^{{{n}}} \frac{{\rho^k}}{{k!}} + "
                    rf"\frac{{\rho^{n}}}{{{n}!}} \sum_{{i=1}}^{{{m}}} \left(\frac{{\rho}}{{{n}}}\right)^i \right)^{{-1}} "
                    rf"= {fraction_to_latex(p0)}"
                ),
                result_text=f"p₀ = {format_fraction(p0)} ≈ {float(p0):.6f}",
            )
        )
    else:
        model_type = "M/M/n/inf"
        model_title = f"M/M/{n}/∞ — {n}-канальная СМО с неограниченной очередью"
        if chi >= 1:
            raise SolverValidationError(
                f"Система с неограниченной очередью неустойчива: загрузка на канал χ = ρ/n = "
                f"{format_fraction(chi)} ≥ 1 (очередь неограниченно растёт)."
            )

        pre_terms = [(rho**k) / math.factorial(k) for k in range(n)]
        tail_sum = ((rho**n) / math.factorial(n)) / (Fraction(1, 1) - chi)
        denom = sum(pre_terms, Fraction(0)) + tail_sum
        p0 = Fraction(1, 1) / denom
        probs = [t * p0 for t in pre_terms]
        for i in range(6):
            probs.append(((rho**n) / math.factorial(n)) * (chi**i) * p0)

        p_refusal = Fraction(0)
        q_rel = Fraction(1, 1)
        p_queue = tail_sum * p0
        l_queue = (
            (rho ** (n + 1)) / (n * math.factorial(n) * ((Fraction(1, 1) - chi) ** 2))
        ) * p0
        t_queue = l_queue / lam

        steps.append(
            QueueingStep(
                title="Шаг 2. Проверка устойчивости и вероятность простоя p₀",
                description=f"Условие стационарности χ = ρ/n = {format_fraction(chi)} < 1 выполнено.",
                formula_latex=(
                    rf"p_0 = \left( \sum_{{k=0}}^{{{n - 1}}} \frac{{\rho^k}}{{k!}} + "
                    rf"\frac{{\rho^{n}}}{{{n}!(1 - \chi)}} \right)^{{-1}} = {fraction_to_latex(p0)}"
                ),
                result_text=f"p₀ = {format_fraction(p0)} ≈ {float(p0):.6f}",
            )
        )

    abs_throughput = lam * q_rel
    avg_busy = abs_throughput / mu
    utilization = avg_busy / n

    if model_type != "M/M/n/0":
        assert l_queue is not None and t_queue is not None
        l_system = avg_busy + l_queue
        t_system = l_system / lam

    probs_tex = ",\\; ".join(
        rf"p_{{{k}}} = {fraction_to_latex(p)}" for k, p in enumerate(probs)
    )
    steps.append(
        QueueingStep(
            title="Шаг 3. Финальные вероятности состояний СМО",
            description="Вычисляем стационарные вероятности pₖ нахождения k заявок в системе.",
            formula_latex=probs_tex,
            result_text="; ".join(
                f"p{k} = {format_fraction(p)} ({float(p) * 100:.2f}%)"
                for k, p in enumerate(probs)
            ),
        )
    )

    steps.append(
        QueueingStep(
            title="Шаг 4. Показатели эффективности обслуживания",
            description="Определяем вероятность отказа, относительную и абсолютную пропускную способность, среднее число занятых каналов.",
            formula_latex=(
                rf"p_{{\text{{отк}}}} = {fraction_to_latex(p_refusal)},\quad "
                rf"Q = 1 - p_{{\text{{отк}}}} = {fraction_to_latex(q_rel)},\quad "
                rf"A = \lambda Q = {fraction_to_latex(abs_throughput)},\quad "
                rf"\bar{{k}} = \frac{{A}}{{\mu}} = {fraction_to_latex(avg_busy)}"
            ),
            result_text=(
                f"p_отк = {format_fraction(p_refusal)} ({float(p_refusal):.6f}), "
                f"Q = {format_fraction(q_rel)} ({float(q_rel):.6f}), "
                f"A = {format_fraction(abs_throughput)} ({float(abs_throughput):.6f}), "
                f"k̄ = {format_fraction(avg_busy)} ({float(avg_busy):.6f})"
            ),
        )
    )

    if model_type != "M/M/n/0":
        assert (
            p_queue is not None
            and l_queue is not None
            and t_queue is not None
            and l_system is not None
            and t_system is not None
        )
        steps.append(
            QueueingStep(
                title="Шаг 5. Характеристики очереди",
                description="Определяем среднюю длину очереди, время ожидания и пребывания заявки в системе.",
                formula_latex=(
                    rf"P_{{\text{{оч}}}} = {fraction_to_latex(p_queue)},\quad "
                    rf"L_{{\text{{оч}}}} = {fraction_to_latex(l_queue)},\quad "
                    rf"T_{{\text{{оч}}}} = {fraction_to_latex(t_queue)},\quad "
                    rf"L_{{\text{{с}}}} = {fraction_to_latex(l_system)},\quad "
                    rf"T_{{\text{{с}}}} = {fraction_to_latex(t_system)}"
                ),
                result_text=(
                    f"L_оч = {float(l_queue):.4f}, T_оч = {float(t_queue):.4f}, "
                    f"L_с = {float(l_system):.4f}, T_с = {float(t_system):.4f}"
                ),
            )
        )

    state_items = [
        QueueingStateProbability(
            state=k,
            label=_state_label(k, n),
            probability=make_formatted_number(p),
            percent=round(float(p) * 100, 2),
        )
        for k, p in enumerate(probs)
    ]

    control_questions = [
        QueueingControlAnswer(
            number=1,
            question="Вероятность простоя каналов обслуживания",
            symbol="p_0",
            value=make_formatted_number(p0),
            explanation=(
                f"Доля времени, когда все {n} каналов свободны: "
                f"p₀ = {format_fraction(p0)} ≈ {float(p0):.6f} ({float(p0) * 100:.2f}%)."
            ),
        ),
        QueueingControlAnswer(
            number=2,
            question="Вероятность отказа в обслуживании",
            symbol=r"p_{\text{отк}}",
            value=make_formatted_number(p_refusal),
            explanation=(
                f"Доля заявок, покидающих СМО необслуженными: "
                f"p_отк = {format_fraction(p_refusal)} ≈ {float(p_refusal):.6f} ({float(p_refusal) * 100:.2f}%)."
            ),
        ),
        QueueingControlAnswer(
            number=3,
            question="Вероятность обслуживания",
            symbol=r"P_{\text{обс}} = Q",
            value=make_formatted_number(q_rel),
            explanation=(
                f"Вероятность того, что поступившая заявка будет принята к обслуживанию: "
                f"Q = 1 − p_отк = {format_fraction(q_rel)} ≈ {float(q_rel):.6f}."
            ),
        ),
        QueueingControlAnswer(
            number=4,
            question="Среднее число каналов, занятых обслуживанием",
            symbol=r"\bar{k}",
            value=make_formatted_number(avg_busy),
            explanation=(
                f"В среднем одновременно занято {format_fraction(avg_busy)} ≈ {float(avg_busy):.4f} "
                f"из {n} каналов (коэффициент занятости {float(utilization) * 100:.2f}%)."
            ),
        ),
        QueueingControlAnswer(
            number=5,
            question="Абсолютная пропускная способность",
            symbol="A",
            value=make_formatted_number(abs_throughput),
            explanation=(
                f"Среднее число заявок, обслуживаемых в единицу времени: "
                f"A = λ · Q = {format_fraction(abs_throughput)} ≈ {float(abs_throughput):.4f}."
            ),
        ),
        QueueingControlAnswer(
            number=6,
            question="Относительная пропускная способность",
            symbol="Q",
            value=make_formatted_number(q_rel),
            explanation=(
                f"Отношение среднего числа обслуженных заявок к числу поступивших: "
                f"Q = {format_fraction(q_rel)} ≈ {float(q_rel):.6f} ({float(q_rel) * 100:.2f}%)."
            ),
        ),
    ]

    summary_latex = (
        rf"p_0 = {fraction_to_latex(p0)},\quad "
        rf"p_{{\text{{отк}}}} = {fraction_to_latex(p_refusal)},\quad "
        rf"Q = {fraction_to_latex(q_rel)},\quad "
        rf"A = {fraction_to_latex(abs_throughput)},\quad "
        rf"\bar{{k}} = {fraction_to_latex(avg_busy)}"
    )

    return QueueingSolution(
        model_type=model_type,
        model_title=model_title,
        channels=n,
        queue_limit=req.queue_limit,
        arrival_rate=make_formatted_number(lam),
        service_time=make_formatted_number(t_serv),
        service_rate=make_formatted_number(mu),
        load_factor=make_formatted_number(rho),
        channel_load=make_formatted_number(chi),
        idle_probability=make_formatted_number(p0),
        refusal_probability=make_formatted_number(p_refusal),
        relative_throughput=make_formatted_number(q_rel),
        absolute_throughput=make_formatted_number(abs_throughput),
        avg_busy_channels=make_formatted_number(avg_busy),
        channel_utilization=make_formatted_number(utilization),
        queue_probability=(
            make_formatted_number(p_queue) if p_queue is not None else None
        ),
        avg_queue_length=(
            make_formatted_number(l_queue) if l_queue is not None else None
        ),
        avg_queue_time=(
            make_formatted_number(t_queue) if t_queue is not None else None
        ),
        avg_system_length=(
            make_formatted_number(l_system) if l_system is not None else None
        ),
        avg_system_time=(
            make_formatted_number(t_system) if t_system is not None else None
        ),
        state_probabilities=state_items,
        steps=steps,
        control_questions=control_questions,
        summary_latex=summary_latex,
    )
