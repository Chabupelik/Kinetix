from __future__ import annotations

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
from app.schemas.simplex import (
    SimplexRequest,
    SimplexSolution,
    SimplexTableau,
)

MAX_SIMPLEX_ITERATIONS = 150


def _compute_deltas_and_obj(
    matrix: list[list[Fraction]],
    rhs: list[Fraction],
    basis: list[int],
    c_vec: list[Fraction],
) -> tuple[list[Fraction], Fraction]:
    num_vars = len(c_vec)
    deltas: list[Fraction] = []
    for j in range(num_vars):
        z_j = sum(
            (c_vec[basis[i]] * matrix[i][j] for i in range(len(basis))),
            Fraction(0),
        )
        deltas.append(z_j - c_vec[j])
    obj = sum(
        (c_vec[basis[i]] * rhs[i] for i in range(len(basis))),
        Fraction(0),
    )
    return deltas, obj


def _pivot(
    matrix: list[list[Fraction]],
    rhs: list[Fraction],
    basis: list[int],
    pivot_row: int,
    pivot_col: int,
) -> None:
    pivot_val = matrix[pivot_row][pivot_col]
    num_cols = len(matrix[0])
    for j in range(num_cols):
        matrix[pivot_row][j] /= pivot_val
    rhs[pivot_row] /= pivot_val

    for i in range(len(matrix)):
        if i == pivot_row:
            continue
        factor = matrix[i][pivot_col]
        if factor == 0:
            continue
        for j in range(num_cols):
            matrix[i][j] -= factor * matrix[pivot_row][j]
        rhs[i] -= factor * rhs[pivot_row]

    basis[pivot_row] = pivot_col


def _build_tableau_snapshot(
    iteration: int,
    phase: int,
    title: str,
    var_names: list[str],
    basis: list[int],
    c_vec: list[Fraction],
    matrix: list[list[Fraction]],
    rhs: list[Fraction],
    deltas: list[Fraction],
    obj_val: Fraction,
    ratios: list[Fraction | None],
    pivot_row: int | None,
    pivot_col: int | None,
    explanation: str,
    negate_display_obj: bool = False,
) -> SimplexTableau:
    display_obj = -obj_val if negate_display_obj else obj_val
    pivot_el = (
        make_formatted_number(matrix[pivot_row][pivot_col])
        if pivot_row is not None and pivot_col is not None
        else None
    )
    return SimplexTableau(
        iteration=iteration,
        phase=phase,
        title=title,
        var_names=list(var_names),
        basis_indices=list(basis),
        basis_names=[var_names[idx] for idx in basis],
        c_b=[make_formatted_number(c_vec[idx]) for idx in basis],
        c_j=[make_formatted_number(val) for val in c_vec],
        rows=[[make_formatted_number(val) for val in row] for row in matrix],
        rhs=[make_formatted_number(val) for val in rhs],
        deltas=[make_formatted_number(val) for val in deltas],
        ratios=[make_formatted_number(r) if r is not None else None for r in ratios],
        objective_value=make_formatted_number(display_obj),
        pivot_row=pivot_row,
        pivot_col=pivot_col,
        pivot_element=pivot_el,
        explanation=explanation,
    )


def _run_simplex_phase(
    matrix: list[list[Fraction]],
    rhs: list[Fraction],
    basis: list[int],
    c_vec: list[Fraction],
    var_names: list[str],
    phase: int,
    start_iter: int,
    tableaux: list[SimplexTableau],
    negate_display_obj: bool,
) -> tuple[str, int]:
    seen_bases: set[tuple[int, ...]] = set()
    iteration = start_iter

    for _ in range(MAX_SIMPLEX_ITERATIONS):
        deltas, obj_val = _compute_deltas_and_obj(matrix, rhs, basis, c_vec)
        neg_cols = [j for j, d in enumerate(deltas) if d < 0]

        if not neg_cols:
            title = (
                f"Фаза {phase} — Итерация {iteration} (оптимум фазы)"
                if phase == 1
                else f"Итерация {iteration} — Оптимальное решение"
            )
            expl = (
                "Все оценки Δ_j ≥ 0. Допустимый базисный план для фазы 1 найден."
                if phase == 1
                else "Все оценки Δ_j ≥ 0 — критерий оптимальности выполнен."
            )
            tableaux.append(
                _build_tableau_snapshot(
                    iteration=iteration,
                    phase=phase,
                    title=title,
                    var_names=var_names,
                    basis=basis,
                    c_vec=c_vec,
                    matrix=matrix,
                    rhs=rhs,
                    deltas=deltas,
                    obj_val=obj_val,
                    ratios=[None] * len(basis),
                    pivot_row=None,
                    pivot_col=None,
                    explanation=expl,
                    negate_display_obj=negate_display_obj,
                )
            )
            return "optimal", iteration + 1

        basis_key = tuple(basis)
        use_bland = basis_key in seen_bases
        seen_bases.add(basis_key)

        if use_bland:
            pivot_col = neg_cols[0]
        else:
            pivot_col = min(neg_cols, key=lambda j: (deltas[j], j))

        ratios: list[Fraction | None] = []
        positive_rows: list[int] = []
        for i in range(len(matrix)):
            a_ik = matrix[i][pivot_col]
            if a_ik > 0:
                ratios.append(rhs[i] / a_ik)
                positive_rows.append(i)
            else:
                ratios.append(None)

        if not positive_rows:
            tableaux.append(
                _build_tableau_snapshot(
                    iteration=iteration,
                    phase=phase,
                    title=f"Итерация {iteration} — Функция не ограничена",
                    var_names=var_names,
                    basis=basis,
                    c_vec=c_vec,
                    matrix=matrix,
                    rhs=rhs,
                    deltas=deltas,
                    obj_val=obj_val,
                    ratios=ratios,
                    pivot_row=None,
                    pivot_col=pivot_col,
                    explanation=(
                        f"В ведущем столбце {var_names[pivot_col]} (Δ = {format_fraction(deltas[pivot_col])} < 0) "
                        "нет положительных элементов. Целевая функция не ограничена."
                    ),
                    negate_display_obj=negate_display_obj,
                )
            )
            return "unbounded", iteration + 1

        pivot_row = min(
            positive_rows,
            key=lambda i: (
                ratios[i] if ratios[i] is not None else Fraction(0),
                basis[i],
            ),
        )
        leaving_name = var_names[basis[pivot_row]]
        entering_name = var_names[pivot_col]
        pivot_val = matrix[pivot_row][pivot_col]
        theta_val = ratios[pivot_row]
        assert theta_val is not None

        phase_prefix = f"Фаза {phase} — " if phase == 1 else ""
        tableaux.append(
            _build_tableau_snapshot(
                iteration=iteration,
                phase=phase,
                title=f"{phase_prefix}Итерация {iteration}",
                var_names=var_names,
                basis=basis,
                c_vec=c_vec,
                matrix=matrix,
                rhs=rhs,
                deltas=deltas,
                obj_val=obj_val,
                ratios=ratios,
                pivot_row=pivot_row,
                pivot_col=pivot_col,
                explanation=(
                    f"Вводим в базис {entering_name} (Δ = {format_fraction(deltas[pivot_col])}), "
                    f"выводим {leaving_name} (min θ = {format_fraction(theta_val)}), "
                    f"разрешающий элемент = {format_fraction(pivot_val)}."
                ),
                negate_display_obj=negate_display_obj,
            )
        )

        _pivot(matrix, rhs, basis, pivot_row, pivot_col)
        iteration += 1

    raise SolverValidationError(
        "Превышено максимальное число итераций симплекс-метода."
    )


def solve_simplex(req: SimplexRequest) -> SimplexSolution:
    """Solve a linear programming problem using exact-fraction (two-phase) simplex."""
    n = len(req.objective)
    for idx, con in enumerate(req.constraints):
        if len(con.coeffs) != n:
            raise SolverValidationError(
                f"Ограничение {idx + 1} содержит {len(con.coeffs)} коэффициентов, ожидалось {n}."
            )

    var_names = (
        list(req.variable_names)
        if req.variable_names and len(req.variable_names) == n
        else [f"x_{i + 1}" for i in range(n)]
    )

    obj_orig = [to_fraction(v) for v in req.objective]
    norm_constraints: list[
        tuple[list[Fraction], Literal["<=", ">=", "="], Fraction]
    ] = []
    for con in req.constraints:
        coeffs = [to_fraction(v) for v in con.coeffs]
        rhs_val = to_fraction(con.rhs)
        sign: Literal["<=", ">=", "="] = con.sign
        if rhs_val < 0:
            coeffs = [-c for c in coeffs]
            rhs_val = -rhs_val
            if sign == "<=":
                sign = ">="
            elif sign == ">=":
                sign = "<="
        norm_constraints.append((coeffs, sign, rhs_val))

    # Count extra variables
    slack_count = 0
    surplus_count = 0
    art_count = 0
    extra_names: list[str] = []
    row_specs: list[
        tuple[list[Fraction], str, Fraction, int | None, int | None, int | None]
    ] = []

    for idx, (coeffs, sign, rhs_val) in enumerate(norm_constraints):
        s_idx: int | None = None
        e_idx: int | None = None
        a_idx: int | None = None
        if sign == "<=":
            slack_count += 1
            s_idx = n + len(extra_names)
            extra_names.append(f"s_{idx + 1}")
        elif sign == ">=":
            surplus_count += 1
            e_idx = n + len(extra_names)
            extra_names.append(f"e_{idx + 1}")
            art_count += 1
            a_idx = n + len(extra_names)
            extra_names.append(f"a_{idx + 1}")
        else:  # "="
            art_count += 1
            a_idx = n + len(extra_names)
            extra_names.append(f"a_{idx + 1}")
        row_specs.append((coeffs, sign, rhs_val, s_idx, e_idx, a_idx))

    all_names = [*var_names, *extra_names]
    total_cols = len(all_names)
    m = len(row_specs)
    matrix: list[list[Fraction]] = [[Fraction(0)] * total_cols for _ in range(m)]
    rhs_vec: list[Fraction] = []
    basis: list[int] = []
    artificial_indices: set[int] = set()

    canonical_desc: list[str] = []
    canonical_latex: list[str] = []

    sense_word = "max" if req.sense == "max" else "min"
    obj_latex = format_linear_expr_latex(obj_orig, var_names)
    canonical_latex.append(rf"F = {obj_latex} \to \{sense_word}")
    if req.sense == "min":
        canonical_desc.append(
            "Задача на минимум сводится к максимизации вспомогательной функции F' = −F."
        )
    else:
        canonical_desc.append("Целевая функция максимизируется (F → max).")

    if art_count > 0:
        canonical_desc.append(
            f"Добавлены балансовые (s: {slack_count}, e: {surplus_count}) и искусственные (a: {art_count}) переменные — применяется двухфазный симплекс-метод."
        )
    else:
        canonical_desc.append(
            f"Добавлены балансовые переменные (s: {slack_count}); все ограничения приведены к виду равенств."
        )

    for i, (coeffs, _sign, rhs_val, s_idx, e_idx, a_idx) in enumerate(row_specs):
        for j in range(n):
            matrix[i][j] = coeffs[j]
        if s_idx is not None:
            matrix[i][s_idx] = Fraction(1)
            basis.append(s_idx)
        if e_idx is not None:
            matrix[i][e_idx] = Fraction(-1)
        if a_idx is not None:
            matrix[i][a_idx] = Fraction(1)
            basis.append(a_idx)
            artificial_indices.add(a_idx)
        rhs_vec.append(rhs_val)
        canonical_latex.append(
            f"{format_linear_expr_latex(matrix[i], all_names)} = {fraction_to_latex(rhs_val)}"
        )

    tableaux: list[SimplexTableau] = []
    next_iter = 0

    if artificial_indices:
        phase1_c = [
            Fraction(-1) if j in artificial_indices else Fraction(0)
            for j in range(total_cols)
        ]
        p1_status, next_iter = _run_simplex_phase(
            matrix=matrix,
            rhs=rhs_vec,
            basis=basis,
            c_vec=phase1_c,
            var_names=all_names,
            phase=1,
            start_iter=0,
            tableaux=tableaux,
            negate_display_obj=True,
        )
        _, p1_obj = _compute_deltas_and_obj(matrix, rhs_vec, basis, phase1_c)
        if p1_status != "optimal" or (-p1_obj) > 0:
            return SimplexSolution(
                status="infeasible",
                sense=req.sense,
                original_var_names=var_names,
                canonical_description=canonical_desc,
                canonical_latex=canonical_latex,
                tableaux=tableaux,
                summary="Система ограничений несовместна (допустимых решений не существует, min W > 0).",
                summary_latex=r"\text{Решений нет (ОДР пуста)}",
            )

        # Drive out any zero-valued artificial variables from basis or drop redundant rows
        rows_to_keep: list[int] = []
        non_art_cols = [j for j in range(total_cols) if j not in artificial_indices]
        for i in range(len(matrix)):
            if basis[i] in artificial_indices:
                pivot_col_candidate = next(
                    (j for j in non_art_cols if matrix[i][j] != 0),
                    None,
                )
                if pivot_col_candidate is not None:
                    _pivot(matrix, rhs_vec, basis, i, pivot_col_candidate)
                    rows_to_keep.append(i)
                # else redundant 0 = 0 row -> drop
            else:
                rows_to_keep.append(i)

        # Strip artificial columns and redundant rows for Phase 2
        col_remap = {old_j: new_j for new_j, old_j in enumerate(non_art_cols)}
        matrix = [[matrix[i][j] for j in non_art_cols] for i in rows_to_keep]
        rhs_vec = [rhs_vec[i] for i in rows_to_keep]
        basis = [col_remap[basis[i]] for i in rows_to_keep]
        all_names = [all_names[j] for j in non_art_cols]

    phase2_c = [
        (obj_orig[j] if req.sense == "max" else -obj_orig[j]) if j < n else Fraction(0)
        for j in range(len(all_names))
    ]

    p2_status, _ = _run_simplex_phase(
        matrix=matrix,
        rhs=rhs_vec,
        basis=basis,
        c_vec=phase2_c,
        var_names=all_names,
        phase=2,
        start_iter=next_iter,
        tableaux=tableaux,
        negate_display_obj=(req.sense == "min"),
    )

    if p2_status == "unbounded":
        unbounded_tex = (
            r"F \to -\infty\text{ (не ограничена снизу)}"
            if req.sense == "min"
            else r"F \to +\infty\text{ (не ограничена сверху)}"
        )
        unbounded_msg = (
            "Целевая функция не ограничена снизу (F → −∞) на области допустимых решений."
            if req.sense == "min"
            else "Целевая функция не ограничена сверху (F → +∞) на области допустимых решений."
        )
        return SimplexSolution(
            status="unbounded",
            sense=req.sense,
            original_var_names=var_names,
            canonical_description=canonical_desc,
            canonical_latex=canonical_latex,
            tableaux=tableaux,
            summary=unbounded_msg,
            summary_latex=unbounded_tex,
        )

    sol_vals = [Fraction(0)] * n
    for i, b_col in enumerate(basis):
        if b_col < n:
            sol_vals[b_col] = rhs_vec[i]

    _, raw_opt = _compute_deltas_and_obj(matrix, rhs_vec, basis, phase2_c)
    optimal_val = -raw_opt if req.sense == "min" else raw_opt

    opt_word = "\\max" if req.sense == "max" else "\\min"
    summary_latex = rf"x^* = ({', '.join(fraction_to_latex(v) for v in sol_vals)}),\quad F_{{{opt_word}}} = {fraction_to_latex(optimal_val)}"
    summary = (
        f"Оптимальное решение найдено: "
        f"{', '.join(f'{name} = {format_fraction(v)}' for name, v in zip(var_names, sol_vals, strict=True))}; "
        f"F* = {format_fraction(optimal_val)}."
    )

    return SimplexSolution(
        status="optimal",
        sense=req.sense,
        original_var_names=var_names,
        canonical_description=canonical_desc,
        canonical_latex=canonical_latex,
        tableaux=tableaux,
        solution_vector=[make_formatted_number(v) for v in sol_vals],
        optimal_value=make_formatted_number(optimal_val),
        summary=summary,
        summary_latex=summary_latex,
    )
