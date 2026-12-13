from __future__ import annotations

import math
from fractions import Fraction
from typing import Literal

from app.core.exceptions import SolverValidationError
from app.domain.formatting import (
    format_fraction,
    format_linear_expr_latex,
    fraction_to_latex,
    make_formatted_number,
    to_fraction,
)
from app.schemas.graphical import (
    GraphicalLineInfo,
    GraphicalPlotData,
    GraphicalRequest,
    GraphicalSolution,
    GraphicalStep,
    GraphicalVertex,
)


def _satisfies(
    x1: Fraction,
    x2: Fraction,
    a1: Fraction,
    a2: Fraction,
    sign: Literal["<=", ">=", "="],
    rhs: Fraction,
) -> bool:
    lhs = a1 * x1 + a2 * x2
    if sign == "<=":
        return lhs <= rhs
    if sign == ">=":
        return lhs >= rhs
    return lhs == rhs


def _clip_line_to_box(
    a1: float,
    a2: float,
    rhs: float,
    x_min: float,
    x_max: float,
    y_min: float,
    y_max: float,
) -> tuple[tuple[float, float], tuple[float, float]] | None:
    """Intersect line a1*x + a2*y = rhs with axis-aligned box."""
    if abs(a1) < 1e-12 and abs(a2) < 1e-12:
        return None
    pts: list[tuple[float, float]] = []
    eps = 1e-9

    if abs(a2) > 1e-12:
        for x in (x_min, x_max):
            y = (rhs - a1 * x) / a2
            if y_min - eps <= y <= y_max + eps:
                pts.append((x, min(max(y, y_min), y_max)))
    if abs(a1) > 1e-12:
        for y in (y_min, y_max):
            x = (rhs - a2 * y) / a1
            if x_min - eps <= x <= x_max + eps:
                pts.append((min(max(x, x_min), x_max), y))

    unique: list[tuple[float, float]] = []
    for p in pts:
        if not any(abs(p[0] - q[0]) < 1e-7 and abs(p[1] - q[1]) < 1e-7 for q in unique):
            unique.append(p)
    if len(unique) < 2:
        return None
    return unique[0], unique[1]


def _sort_polygon_ccw(
    points: list[tuple[Fraction, Fraction]],
) -> list[tuple[Fraction, Fraction]]:
    if len(points) <= 2:
        return points
    cx = sum((p[0] for p in points), Fraction(0)) / len(points)
    cy = sum((p[1] for p in points), Fraction(0)) / len(points)
    return sorted(
        points,
        key=lambda p: math.atan2(float(p[1] - cy), float(p[0] - cx)),
    )


def solve_graphical(req: GraphicalRequest) -> GraphicalSolution:
    """Solve a 2-variable linear programming problem via the graphical method."""
    c1 = to_fraction(req.c1)
    c2 = to_fraction(req.c2)

    user_lines: list[
        tuple[Fraction, Fraction, Literal["<=", ">=", "="], Fraction, str]
    ] = []
    for idx, con in enumerate(req.constraints):
        a1 = to_fraction(con.a1)
        a2 = to_fraction(con.a2)
        rhs = to_fraction(con.rhs)
        label = con.label or f"({idx + 1})"
        if a1 == 0 and a2 == 0:
            raise SolverValidationError(
                f"Ограничение {label} имеет нулевые коэффициенты при обеих переменных."
            )
        user_lines.append((a1, a2, con.sign, rhs, label))

    all_constraints = list(user_lines)
    if req.non_negative_x1:
        all_constraints.append((Fraction(1), Fraction(0), ">=", Fraction(0), "x1≥0"))
    if req.non_negative_x2:
        all_constraints.append((Fraction(0), Fraction(1), ">=", Fraction(0), "x2≥0"))

    # Step 1: Boundary lines & intercepts
    step1_latex: list[str] = []
    intercept_points: list[tuple[float, float]] = [(0.0, 0.0)]
    raw_line_infos: list[tuple[int, str, str, str, Fraction, Fraction, Fraction]] = []

    for idx, (a1, a2, sign, rhs, label) in enumerate(user_lines, start=1):
        expr = format_linear_expr_latex([a1, a2], ["x_1", "x_2"])
        sign_tex = r"\le" if sign == "<=" else (r"\ge" if sign == ">=" else "=")
        eq_tex = f"{expr} = {fraction_to_latex(rhs)}"
        step1_latex.append(
            rf"\text{{{label}:}}\quad {expr} {sign_tex} {fraction_to_latex(rhs)}"
        )

        parts: list[str] = []
        if a1 != 0:
            x_int = rhs / a1
            parts.append(f"({format_fraction(x_int)}; 0)")
            intercept_points.append((float(x_int), 0.0))
        if a2 != 0:
            y_int = rhs / a2
            parts.append(f"(0; {format_fraction(y_int)})")
            intercept_points.append((0.0, float(y_int)))
        intercepts_text = ", ".join(parts) if parts else "—"
        raw_line_infos.append((idx, label, eq_tex, intercepts_text, a1, a2, rhs))

    # Step 2: Pairwise intersections & feasibility
    candidates: list[tuple[Fraction, Fraction]] = []
    for i in range(len(all_constraints)):
        a1_i, a2_i, _, b_i, _ = all_constraints[i]
        for j in range(i + 1, len(all_constraints)):
            a1_j, a2_j, _, b_j, _ = all_constraints[j]
            det = a1_i * a2_j - a2_i * a1_j
            if det == 0:
                continue
            x1 = (b_i * a2_j - a2_i * b_j) / det
            x2 = (a1_i * b_j - b_i * a1_j) / det
            if all(
                _satisfies(x1, x2, ca1, ca2, csign, crhs)
                for ca1, ca2, csign, crhs, _ in all_constraints
            ):
                if (x1, x2) not in candidates:
                    candidates.append((x1, x2))

    # Determine viewport bounds cleanly before rendering
    all_pts_float: list[tuple[float, float]] = [
        *intercept_points,
        *[(float(p[0]), float(p[1])) for p in candidates],
    ]
    xs = [p[0] for p in all_pts_float] or [0.0, 5.0]
    ys = [p[1] for p in all_pts_float] or [0.0, 5.0]
    span_x = max(max(xs) - min(xs), 4.0)
    span_y = max(max(ys) - min(ys), 4.0)
    x_min = min(0.0, min(xs)) - 0.15 * span_x
    x_max = max(2.0, max(xs)) + 0.2 * span_x
    y_min = min(0.0, min(ys)) - 0.15 * span_y
    y_max = max(2.0, max(ys)) + 0.2 * span_y

    if req.non_negative_x1:
        x_min = max(-0.8, x_min)
    if req.non_negative_x2:
        y_min = max(-0.8, y_min)

    line_infos = [
        GraphicalLineInfo(
            index=idx,
            label=label,
            equation_latex=eq_tex,
            intercepts_text=intercepts_text,
            segment=_clip_line_to_box(
                float(a1), float(a2), float(rhs), x_min, x_max, y_min, y_max
            ),
        )
        for idx, label, eq_tex, intercepts_text, a1, a2, rhs in raw_line_infos
    ]

    obj_tex = format_linear_expr_latex([c1, c2], ["x_1", "x_2"])
    sense_tex = r"\max" if req.sense == "max" else r"\min"
    objective_latex = rf"F(x_1, x_2) = {obj_tex} \to \{sense_tex}"

    if not candidates:
        infeasible_steps = [
            GraphicalStep(
                title="Шаг 1. Граничные прямые и полуплоскости",
                description="Построим граничные прямые ограничений и определим допустимые полуплоскости.",
                latex=step1_latex,
            ),
            GraphicalStep(
                title="Шаг 2. Область допустимых решений (ОДР)",
                description="Пересечение всех полуплоскостей пусто — совместных точек не найдено.",
                latex=[r"\text{ОДР} = \varnothing"],
            ),
        ]
        return GraphicalSolution(
            status="infeasible",
            sense=req.sense,
            is_bounded_region=True,
            multiple_optima=False,
            objective_latex=objective_latex,
            steps=infeasible_steps,
            plot=GraphicalPlotData(
                x_min=x_min,
                x_max=x_max,
                y_min=y_min,
                y_max=y_max,
                lines=line_infos,
                feasible_polygon=[],
                vertices=[],
                gradient_vector=(float(c1), float(c2)),
            ),
            summary="Система ограничений несовместна — область допустимых решений пуста.",
            summary_latex=r"\text{Решений нет (ОДР пуста)}",
        )

    # Check recession cone for unboundedness
    dir_candidates: list[tuple[Fraction, Fraction]] = [
        (Fraction(1), Fraction(0)),
        (Fraction(-1), Fraction(0)),
        (Fraction(0), Fraction(1)),
        (Fraction(0), Fraction(-1)),
    ]
    for a1, a2, _, _, _ in all_constraints:
        dir_candidates.append((-a2, a1))
        dir_candidates.append((a2, -a1))

    recession_dirs: list[tuple[Fraction, Fraction]] = []
    for d1, d2 in dir_candidates:
        if d1 == 0 and d2 == 0:
            continue
        ok = True
        for ca1, ca2, csign, _, _ in all_constraints:
            dot = ca1 * d1 + ca2 * d2
            if csign == "<=" and dot > 0:
                ok = False
                break
            if csign == ">=" and dot < 0:
                ok = False
                break
            if csign == "=" and dot != 0:
                ok = False
                break
        if ok:
            recession_dirs.append((d1, d2))

    is_bounded_region = len(recession_dirs) == 0
    is_unbounded_obj = False
    for d1, d2 in recession_dirs:
        improve = c1 * d1 + c2 * d2
        if (req.sense == "max" and improve > 0) or (req.sense == "min" and improve < 0):
            is_unbounded_obj = True
            break

    ordered = _sort_polygon_ccw(candidates)

    # Compute shaded polygon for plotting (clipped to box if unbounded)
    if is_bounded_region:
        poly_coords = [(float(p[0]), float(p[1])) for p in ordered]
    else:
        box_constraints = [
            *all_constraints,
            (Fraction(1), Fraction(0), "<=", to_fraction(x_max), "box_xmax"),
            (Fraction(1), Fraction(0), ">=", to_fraction(x_min), "box_xmin"),
            (Fraction(0), Fraction(1), "<=", to_fraction(y_max), "box_ymax"),
            (Fraction(0), Fraction(1), ">=", to_fraction(y_min), "box_ymin"),
        ]
        clipped_pts: list[tuple[Fraction, Fraction]] = []
        for i in range(len(box_constraints)):
            a1_i, a2_i, _, b_i, _ = box_constraints[i]
            for j in range(i + 1, len(box_constraints)):
                a1_j, a2_j, _, b_j, _ = box_constraints[j]
                det = a1_i * a2_j - a2_i * a1_j
                if det == 0:
                    continue
                x1 = (b_i * a2_j - a2_i * b_j) / det
                x2 = (a1_i * b_j - b_i * a1_j) / det
                if all(
                    _satisfies(x1, x2, ca1, ca2, csign, crhs)
                    for ca1, ca2, csign, crhs, _ in box_constraints
                ):
                    if (x1, x2) not in clipped_pts:
                        clipped_pts.append((x1, x2))
        poly_coords = [
            (float(p[0]), float(p[1])) for p in _sort_polygon_ccw(clipped_pts)
        ]

    # Step 3: Evaluate vertices
    vertex_objs = [c1 * p[0] + c2 * p[1] for p in ordered]
    best_obj = max(vertex_objs) if req.sense == "max" else min(vertex_objs)

    labels = [
        chr(ord("A") + idx) if idx < 26 else f"P{idx + 1}"
        for idx in range(len(ordered))
    ]
    vertices: list[GraphicalVertex] = []
    vertex_latex: list[str] = []
    optimal_vertices: list[GraphicalVertex] = []

    for lbl, (vx1, vx2), val in zip(labels, ordered, vertex_objs, strict=True):
        is_opt = (not is_unbounded_obj) and (val == best_obj)
        v = GraphicalVertex(
            label=lbl,
            x1=make_formatted_number(vx1),
            x2=make_formatted_number(vx2),
            objective_value=make_formatted_number(val),
            is_optimal=is_opt,
        )
        vertices.append(v)
        if is_opt:
            optimal_vertices.append(v)
        vertex_latex.append(
            rf"{lbl}({fraction_to_latex(vx1)};\; {fraction_to_latex(vx2)}) \Rightarrow "
            rf"F({lbl}) = {fraction_to_latex(val)}"
        )

    steps: list[GraphicalStep] = [
        GraphicalStep(
            title="Шаг 1. Построение граничных прямых",
            description="Найдём точки пересечения граничных прямых с осями координат.",
            latex=step1_latex,
        ),
        GraphicalStep(
            title="Шаг 2. Угловые точки области допустимых решений",
            description=(
                "ОДР является выпуклым многоугольником."
                if is_bounded_region
                else "ОДР является неограниченной выпуклой областью."
            ),
            latex=vertex_latex,
        ),
        GraphicalStep(
            title="Шаг 3. Вектор-градиент и линии уровня",
            description=(
                f"Градиент целевой функции c = ({format_fraction(c1)}; {format_fraction(c2)}). "
                + (
                    "Перемещаем линию уровня в направлении градиента до крайней точки ОДР."
                    if req.sense == "max"
                    else "Перемещаем линию уровня против направления градиента до крайней точки ОДР."
                )
            ),
            latex=[
                rf"\vec{{c}} = ({fraction_to_latex(c1)};\; {fraction_to_latex(c2)})"
            ],
        ),
    ]

    if is_unbounded_obj:
        unbounded_tex = (
            r"F \to -\infty\text{ (не ограничена снизу)}"
            if req.sense == "min"
            else r"F \to +\infty\text{ (не ограничена сверху)}"
        )
        unbounded_msg = (
            "Целевая функция не ограничена снизу (F → −∞) на неограниченной области допустимых решений."
            if req.sense == "min"
            else "Целевая функция не ограничена сверху (F → +∞) на неограниченной области допустимых решений."
        )
        steps.append(
            GraphicalStep(
                title="Шаг 4. Вывод",
                description=unbounded_msg,
                latex=[unbounded_tex],
            )
        )
        return GraphicalSolution(
            status="unbounded",
            sense=req.sense,
            is_bounded_region=False,
            multiple_optima=False,
            objective_latex=objective_latex,
            steps=steps,
            plot=GraphicalPlotData(
                x_min=x_min,
                x_max=x_max,
                y_min=y_min,
                y_max=y_max,
                lines=line_infos,
                feasible_polygon=poly_coords,
                vertices=vertices,
                gradient_vector=(float(c1), float(c2)),
            ),
            summary=unbounded_msg,
            summary_latex=unbounded_tex,
        )

    multiple_optima = len(optimal_vertices) >= 2
    primary_opt = optimal_vertices[0]
    optimal_level_line = _clip_line_to_box(
        float(c1), float(c2), float(best_obj), x_min, x_max, y_min, y_max
    )
    optimal_edge = (
        (
            (optimal_vertices[0].x1.value, optimal_vertices[0].x2.value),
            (optimal_vertices[-1].x1.value, optimal_vertices[-1].x2.value),
        )
        if multiple_optima
        else None
    )

    opt_word = r"\max" if req.sense == "max" else r"\min"
    if multiple_optima:
        opt_names = ", ".join(v.label for v in optimal_vertices)
        summary = (
            f"Бесконечно много оптимальных решений на отрезке [{opt_names}]: "
            f"F* = {format_fraction(best_obj)}."
        )
        summary_latex = rf"\text{{Отрезок }} [{opt_names}],\quad F_{{{opt_word}}} = {fraction_to_latex(best_obj)}"
    else:
        summary = (
            f"Оптимальное решение достигнуто в точке {primary_opt.label}"
            f"({primary_opt.x1.exact}; {primary_opt.x2.exact}), "
            f"F* = {format_fraction(best_obj)}."
        )
        summary_latex = (
            rf"{primary_opt.label}({primary_opt.x1.latex};\; {primary_opt.x2.latex}),\quad "
            rf"F_{{{opt_word}}} = {fraction_to_latex(best_obj)}"
        )

    steps.append(
        GraphicalStep(
            title="Шаг 4. Оптимальное решение",
            description=summary,
            latex=[summary_latex],
        )
    )

    return GraphicalSolution(
        status="optimal",
        sense=req.sense,
        is_bounded_region=is_bounded_region,
        multiple_optima=multiple_optima,
        objective_latex=objective_latex,
        steps=steps,
        plot=GraphicalPlotData(
            x_min=x_min,
            x_max=x_max,
            y_min=y_min,
            y_max=y_max,
            lines=line_infos,
            feasible_polygon=poly_coords,
            vertices=vertices,
            gradient_vector=(float(c1), float(c2)),
            optimal_level_line=optimal_level_line,
            optimal_edge=optimal_edge,
        ),
        optimal_point=(primary_opt.x1, primary_opt.x2),
        optimal_value=make_formatted_number(best_obj),
        summary=summary,
        summary_latex=summary_latex,
    )
