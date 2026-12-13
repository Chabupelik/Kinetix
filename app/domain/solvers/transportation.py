from __future__ import annotations

from collections import deque
from fractions import Fraction
from typing import Literal

from app.core.exceptions import SolverValidationError
from app.domain.formatting import (
    format_fraction,
    fraction_to_latex,
    make_formatted_number,
    to_fraction,
)
from app.schemas.transportation import (
    TransportationCellInfo,
    TransportationIteration,
    TransportationRequest,
    TransportationSolution,
)

MAX_TRANSPORTATION_ITERATIONS = 100


class _UnionFind:
    """Disjoint-set structure to keep the transportation basis acyclic."""

    def __init__(self, size: int) -> None:
        self.parent = list(range(size))

    def find(self, x: int) -> int:
        while self.parent[x] != x:
            self.parent[x] = self.parent[self.parent[x]]
            x = self.parent[x]
        return x

    def union(self, a: int, b: int) -> bool:
        ra, rb = self.find(a), self.find(b)
        if ra == rb:
            return False
        self.parent[rb] = ra
        return True


def _validate_and_prepare(
    req: TransportationRequest,
) -> tuple[
    list[Fraction],
    list[Fraction],
    list[list[Fraction]],
    list[str],
    list[str],
    bool,
    str,
    int | None,
    int | None,
]:
    m = len(req.supplies)
    n = len(req.demands)

    if len(req.costs) != m:
        raise SolverValidationError(
            f"Число строк матрицы тарифов ({len(req.costs)}) не совпадает с числом поставщиков ({m})."
        )
    for row_idx, row in enumerate(req.costs):
        if len(row) != n:
            raise SolverValidationError(
                f"Строка {row_idx + 1} матрицы тарифов имеет длину {len(row)}, ожидалось {n}."
            )

    supplies = [to_fraction(val) for val in req.supplies]
    demands = [to_fraction(val) for val in req.demands]
    costs = [[to_fraction(val) for val in row] for row in req.costs]

    if any(s <= 0 for s in supplies):
        raise SolverValidationError(
            "Все запасы поставщиков должны быть строго больше 0."
        )
    if any(d <= 0 for d in demands):
        raise SolverValidationError(
            "Все потребности потребителей должны быть строго больше 0."
        )
    if any(c < 0 for row in costs for c in row):
        raise SolverValidationError("Тарифы перевозок не могут быть отрицательными.")

    supplier_labels = (
        list(req.supplier_labels)
        if req.supplier_labels and len(req.supplier_labels) == m
        else [f"A{i + 1}" for i in range(m)]
    )
    consumer_labels = (
        list(req.consumer_labels)
        if req.consumer_labels and len(req.consumer_labels) == n
        else [f"B{j + 1}" for j in range(n)]
    )

    total_supply = sum(supplies, Fraction(0))
    total_demand = sum(demands, Fraction(0))

    fictitious_row: int | None = None
    fictitious_col: int | None = None

    if total_supply == total_demand:
        is_balanced = True
        balance_note = (
            f"Задача закрытая (сбалансированная): "
            f"Σa_i = {format_fraction(total_supply)} = Σb_j = {format_fraction(total_demand)}."
        )
    elif total_supply > total_demand:
        is_balanced = False
        diff = total_supply - total_demand
        demands.append(diff)
        for cost_row in costs:
            cost_row.append(Fraction(0))
        consumer_labels.append(f"B{n + 1} (фикт.)")
        fictitious_col = n
        balance_note = (
            f"Задача открытая: Σa_i = {format_fraction(total_supply)} > "
            f"Σb_j = {format_fraction(total_demand)}. Добавлен фиктивный потребитель "
            f"{consumer_labels[-1]} с потребностью {format_fraction(diff)} и нулевыми тарифами."
        )
    else:
        is_balanced = False
        diff = total_demand - total_supply
        supplies.append(diff)
        costs.append([Fraction(0) for _ in range(n)])
        supplier_labels.append(f"A{m + 1} (фикт.)")
        fictitious_row = m
        balance_note = (
            f"Задача открытая: Σa_i = {format_fraction(total_supply)} < "
            f"Σb_j = {format_fraction(total_demand)}. Добавлен фиктивный поставщик "
            f"{supplier_labels[-1]} с запасом {format_fraction(diff)} и нулевыми тарифами."
        )

    return (
        supplies,
        demands,
        costs,
        supplier_labels,
        consumer_labels,
        is_balanced,
        balance_note,
        fictitious_row,
        fictitious_col,
    )


def _initial_northwest(
    supplies: list[Fraction],
    demands: list[Fraction],
    supplier_labels: list[str],
    consumer_labels: list[str],
) -> tuple[list[list[Fraction]], set[tuple[int, int]], list[str]]:
    m, n = len(supplies), len(demands)
    rem_a = list(supplies)
    rem_b = list(demands)
    alloc = [[Fraction(0) for _ in range(n)] for _ in range(m)]
    basis: set[tuple[int, int]] = set()
    log: list[str] = []

    i, j = 0, 0
    while i < m and j < n:
        qty = min(rem_a[i], rem_b[j])
        alloc[i][j] = qty
        basis.add((i, j))
        log.append(
            f"({supplier_labels[i]}, {consumer_labels[j]}): min({format_fraction(rem_a[i])}, "
            f"{format_fraction(rem_b[j])}) = {format_fraction(qty)}"
        )
        rem_a[i] -= qty
        rem_b[j] -= qty

        if rem_a[i] == 0 and rem_b[j] == 0:
            if i + 1 < m:
                i += 1
            else:
                j += 1
        elif rem_a[i] == 0:
            i += 1
        else:
            j += 1

    return alloc, basis, log


def _initial_least_cost(
    supplies: list[Fraction],
    demands: list[Fraction],
    costs: list[list[Fraction]],
    supplier_labels: list[str],
    consumer_labels: list[str],
    fictitious_row: int | None,
    fictitious_col: int | None,
) -> tuple[list[list[Fraction]], set[tuple[int, int]], list[str]]:
    m, n = len(supplies), len(demands)
    rem_a = list(supplies)
    rem_b = list(demands)
    alloc = [[Fraction(0) for _ in range(n)] for _ in range(m)]
    basis: set[tuple[int, int]] = set()
    log: list[str] = []

    active_rows = set(range(m))
    active_cols = set(range(n))

    while active_rows and active_cols:
        candidates: list[tuple[int, Fraction, Fraction, int, int]] = []
        for i in active_rows:
            for j in active_cols:
                is_fict = int(i == fictitious_row or j == fictitious_col)
                possible = min(rem_a[i], rem_b[j])
                candidates.append((is_fict, costs[i][j], -possible, i, j))
        _, _, _, best_i, best_j = min(candidates)

        qty = min(rem_a[best_i], rem_b[best_j])
        alloc[best_i][best_j] = qty
        basis.add((best_i, best_j))
        log.append(
            f"({supplier_labels[best_i]}, {consumer_labels[best_j]}), c = {format_fraction(costs[best_i][best_j])}: "
            f"min({format_fraction(rem_a[best_i])}, {format_fraction(rem_b[best_j])}) = {format_fraction(qty)}"
        )
        rem_a[best_i] -= qty
        rem_b[best_j] -= qty

        if rem_a[best_i] == 0 and rem_b[best_j] == 0:
            if len(active_rows) > 1 or len(active_cols) == 1:
                active_rows.remove(best_i)
            else:
                active_cols.remove(best_j)
        elif rem_a[best_i] == 0:
            active_rows.remove(best_i)
        else:
            active_cols.remove(best_j)

    return alloc, basis, log


def _ensure_non_degenerate_basis(
    basis: set[tuple[int, int]],
    costs: list[list[Fraction]],
    m: int,
    n: int,
    supplier_labels: list[str],
    consumer_labels: list[str],
) -> tuple[bool, str | None]:
    required = m + n - 1
    if len(basis) == required:
        return False, None

    uf = _UnionFind(m + n)
    for i, j in sorted(basis):
        uf.union(i, m + j)

    added: list[str] = []
    while len(basis) < required:
        best_cell: tuple[Fraction, int, int] | None = None
        for i in range(m):
            for j in range(n):
                if (i, j) in basis:
                    continue
                if uf.find(i) != uf.find(m + j):
                    candidate = (costs[i][j], i, j)
                    if best_cell is None or candidate < best_cell:
                        best_cell = candidate
        if best_cell is None:
            break
        _, bi, bj = best_cell
        basis.add((bi, bj))
        uf.union(bi, m + bj)
        added.append(
            f"({supplier_labels[bi]}, {consumer_labels[bj]}) с тарифом {format_fraction(costs[bi][bj])}"
        )

    note = (
        f"План вырожденный (занятых клеток меньше m + n − 1 = {required}). "
        f"Для замыкания базиса добавлена нулевая базисная перевозка 0* в клетку: {', '.join(added)}."
    )
    return True, note


def _compute_potentials(
    basis: set[tuple[int, int]],
    costs: list[list[Fraction]],
    m: int,
    n: int,
) -> tuple[list[Fraction], list[Fraction], list[str]]:
    u: list[Fraction | None] = [None] * m
    v: list[Fraction | None] = [None] * n
    equations: list[str] = []

    row_adj: list[list[int]] = [[] for _ in range(m)]
    col_adj: list[list[int]] = [[] for _ in range(n)]
    for i, j in sorted(basis):
        row_adj[i].append(j)
        col_adj[j].append(i)

    u[0] = Fraction(0)
    equations.append("u_1 = 0")
    queue: deque[tuple[Literal["row", "col"], int]] = deque([("row", 0)])

    while queue:
        kind, idx = queue.popleft()
        if kind == "row":
            curr_u = u[idx]
            assert curr_u is not None
            for j in row_adj[idx]:
                if v[j] is None:
                    new_v = costs[idx][j] - curr_u
                    v[j] = new_v
                    equations.append(
                        f"u_{{{idx + 1}}} + v_{{{j + 1}}} = {fraction_to_latex(costs[idx][j])} "
                        f"\\Rightarrow v_{{{j + 1}}} = {fraction_to_latex(new_v)}"
                    )
                    queue.append(("col", j))
        else:
            curr_v = v[idx]
            assert curr_v is not None
            for i in col_adj[idx]:
                if u[i] is None:
                    new_u = costs[i][idx] - curr_v
                    u[i] = new_u
                    equations.append(
                        f"u_{{{i + 1}}} + v_{{{idx + 1}}} = {fraction_to_latex(costs[i][idx])} "
                        f"\\Rightarrow u_{{{i + 1}}} = {fraction_to_latex(new_u)}"
                    )
                    queue.append(("row", i))

    resolved_u = [val if val is not None else Fraction(0) for val in u]
    resolved_v = [val if val is not None else Fraction(0) for val in v]
    return resolved_u, resolved_v, equations


def _find_cycle(
    basis: set[tuple[int, int]],
    enter_cell: tuple[int, int],
    m: int,
    n: int,
) -> list[tuple[int, int, Literal["+", "-"]]]:
    row_cols: dict[int, list[int]] = {i: [] for i in range(m)}
    col_rows: dict[int, list[int]] = {j: [] for j in range(n)}
    for r, c in sorted(basis):
        row_cols[r].append(c)
        col_rows[c].append(r)

    er, ec = enter_cell
    visited_states: set[tuple[int, int, bool]] = set()

    def dfs(
        r: int,
        c: int,
        move_horizontal: bool,
        path: list[tuple[int, int]],
    ) -> list[tuple[int, int]] | None:
        if move_horizontal:
            for nc in row_cols[r]:
                if nc == c:
                    continue
                if len(path) >= 3 and nc == ec:
                    # Next step vertically can return directly to enter_cell (er, ec)
                    return [*path, (r, nc)]
                state = (r, nc, False)
                if state not in visited_states and (r, nc) not in path:
                    visited_states.add(state)
                    res = dfs(r, nc, False, [*path, (r, nc)])
                    if res is not None:
                        return res
        else:
            for nr in col_rows[c]:
                if nr == r:
                    continue
                if len(path) >= 3 and nr == er:
                    return [*path, (nr, c)]
                state = (nr, c, True)
                if state not in visited_states and (nr, c) not in path:
                    visited_states.add(state)
                    res = dfs(nr, c, True, [*path, (nr, c)])
                    if res is not None:
                        return res
        return None

    raw_cycle = dfs(er, ec, True, [enter_cell])
    if raw_cycle is None:
        raw_cycle = dfs(er, ec, False, [enter_cell])
    if raw_cycle is None:
        raise SolverValidationError("Не удалось построить замкнутый цикл пересчёта.")

    signed: list[tuple[int, int, Literal["+", "-"]]] = []
    for idx, (r, c) in enumerate(raw_cycle):
        sign: Literal["+", "-"] = "+" if idx % 2 == 0 else "-"
        signed.append((r, c, sign))
    return signed


def _total_cost(alloc: list[list[Fraction]], costs: list[list[Fraction]]) -> Fraction:
    return sum(
        (
            alloc[i][j] * costs[i][j]
            for i in range(len(alloc))
            for j in range(len(alloc[0]))
        ),
        Fraction(0),
    )


def solve_transportation(req: TransportationRequest) -> TransportationSolution:
    """Solve a transportation problem step-by-step using the method of potentials."""
    (
        supplies,
        demands,
        costs,
        supplier_labels,
        consumer_labels,
        is_balanced,
        balance_note,
        fictitious_row,
        fictitious_col,
    ) = _validate_and_prepare(req)

    m, n = len(supplies), len(demands)

    if req.initial_method == "northwest":
        alloc, basis, init_log = _initial_northwest(
            supplies, demands, supplier_labels, consumer_labels
        )
        method_label = "методом северо-западного угла"
    else:
        alloc, basis, init_log = _initial_least_cost(
            supplies,
            demands,
            costs,
            supplier_labels,
            consumer_labels,
            fictitious_row,
            fictitious_col,
        )
        method_label = "методом минимального элемента"

    iterations: list[TransportationIteration] = []
    has_alternative_optima = False

    for step_idx in range(1, MAX_TRANSPORTATION_ITERATIONS + 1):
        degen_resolved, degen_note = _ensure_non_degenerate_basis(
            basis, costs, m, n, supplier_labels, consumer_labels
        )
        u_vals, v_vals, equations_latex = _compute_potentials(basis, costs, m, n)

        deltas: dict[tuple[int, int], Fraction] = {}
        min_delta = Fraction(0)
        entering_cell: tuple[int, int] | None = None

        for i in range(m):
            for j in range(n):
                if (i, j) in basis:
                    continue
                delta = costs[i][j] - (u_vals[i] + v_vals[j])
                deltas[(i, j)] = delta
                if delta < min_delta:
                    min_delta = delta
                    entering_cell = (i, j)

        current_cost = _total_cost(alloc, costs)

        if entering_cell is None:
            has_alternative_optima = any(d == 0 for d in deltas.values())
            cells_grid = _build_cells_grid(
                m, n, costs, alloc, basis, deltas, cycle=[], entering=None, leaving=None
            )
            title = (
                f"Итерация {step_idx} — Оптимальный план найден"
                if step_idx > 1
                else f"Опорный план ({method_label}) уже оптимален"
            )
            desc = (
                "Все оценки свободных клеток Δ_ij = c_ij − (u_i + v_j) ≥ 0. "
                f"Оптимальная стоимость перевозок F* = {format_fraction(current_cost)}."
            )
            if has_alternative_optima:
                desc += " Присутствуют нулевые оценки Δ_ij = 0 — существуют альтернативные оптимальные планы."

            iterations.append(
                TransportationIteration(
                    step_index=step_idx,
                    title=title,
                    description=desc,
                    total_cost=make_formatted_number(current_cost),
                    u_potentials=[make_formatted_number(u) for u in u_vals],
                    v_potentials=[make_formatted_number(v) for v in v_vals],
                    equations_latex=equations_latex,
                    cells=cells_grid,
                    is_optimal=True,
                    degeneracy_resolved=degen_resolved,
                    degeneracy_note=degen_note,
                )
            )
            break

        cycle = _find_cycle(basis, entering_cell, m, n)
        minus_cells = [(r, c) for r, c, sign in cycle if sign == "-"]
        theta = min(alloc[r][c] for r, c in minus_cells)
        leaving_cell = next((r, c) for r, c in minus_cells if alloc[r][c] == theta)

        cells_grid = _build_cells_grid(
            m,
            n,
            costs,
            alloc,
            basis,
            deltas,
            cycle=cycle,
            entering=entering_cell,
            leaving=leaving_cell,
        )

        er, ec = entering_cell
        lr, lc = leaving_cell
        cycle_str = " → ".join(
            f"({supplier_labels[r]}, {consumer_labels[c]})[{sign}]"
            for r, c, sign in cycle
        )
        title = (
            f"Итерация {step_idx}: опорный план ({method_label})"
            if step_idx == 1
            else f"Итерация {step_idx}: пересчёт плана"
        )
        desc = (
            f"Наименьшая отрицательная оценка Δ({supplier_labels[er]}, {consumer_labels[ec]}) = "
            f"{format_fraction(min_delta)} < 0. Цикл: {cycle_str}. "
            f"Шаг пересчёта θ = {format_fraction(theta)}, выводим клетку "
            f"({supplier_labels[lr]}, {consumer_labels[lc]})."
        )

        iterations.append(
            TransportationIteration(
                step_index=step_idx,
                title=title,
                description=desc,
                total_cost=make_formatted_number(current_cost),
                u_potentials=[make_formatted_number(u) for u in u_vals],
                v_potentials=[make_formatted_number(v) for v in v_vals],
                equations_latex=equations_latex,
                cells=cells_grid,
                entering_cell=entering_cell,
                leaving_cell=leaving_cell,
                theta=make_formatted_number(theta),
                cycle=cycle,
                is_optimal=False,
                degeneracy_resolved=degen_resolved,
                degeneracy_note=degen_note,
            )
        )

        # Apply reallocation along the cycle
        for r, c, sign in cycle:
            if sign == "+":
                alloc[r][c] += theta
            else:
                alloc[r][c] -= theta
        basis.remove(leaving_cell)
        basis.add(entering_cell)
    else:
        raise SolverValidationError(
            "Превышено максимальное число итераций метода потенциалов."
        )

    optimal_cost = _total_cost(alloc, costs)
    terms = [
        f"{fraction_to_latex(costs[i][j])} \\cdot {fraction_to_latex(alloc[i][j])}"
        for i in range(m)
        for j in range(n)
        if alloc[i][j] > 0
    ]
    summary_latex = (
        rf"F_{{\min}} = {' + '.join(terms)} = {fraction_to_latex(optimal_cost)}"
        if terms
        else "F_{\\min} = 0"
    )

    notes: list[str] = []
    if has_alternative_optima:
        notes.append(
            "Найдена нулевая оценка свободной клетки (Δ_ij = 0), поэтому задача допускает альтернативные оптимальные планы с той же минимальной стоимостью."
        )

    return TransportationSolution(
        is_balanced=is_balanced,
        balance_note=balance_note,
        initial_method=req.initial_method,
        supplier_labels=supplier_labels,
        consumer_labels=consumer_labels,
        balanced_supplies=[make_formatted_number(s) for s in supplies],
        balanced_demands=[make_formatted_number(d) for d in demands],
        initial_allocation_log=init_log,
        iterations=iterations,
        optimal_cost=make_formatted_number(optimal_cost),
        optimal_plan=[
            [make_formatted_number(alloc[i][j]) for j in range(n)] for i in range(m)
        ],
        has_alternative_optima=has_alternative_optima,
        summary_latex=summary_latex,
        notes=notes,
    )


def _build_cells_grid(
    m: int,
    n: int,
    costs: list[list[Fraction]],
    alloc: list[list[Fraction]],
    basis: set[tuple[int, int]],
    deltas: dict[tuple[int, int], Fraction],
    cycle: list[tuple[int, int, Literal["+", "-"]]],
    entering: tuple[int, int] | None,
    leaving: tuple[int, int] | None,
) -> list[list[TransportationCellInfo]]:
    cycle_map: dict[tuple[int, int], Literal["+", "-"]] = {
        (r, c): sign for r, c, sign in cycle
    }
    grid: list[list[TransportationCellInfo]] = []
    for i in range(m):
        row_cells: list[TransportationCellInfo] = []
        for j in range(n):
            is_basic = (i, j) in basis
            val = alloc[i][j]
            row_cells.append(
                TransportationCellInfo(
                    row=i,
                    col=j,
                    cost=make_formatted_number(costs[i][j]),
                    allocation=make_formatted_number(val) if is_basic else None,
                    is_basic=is_basic,
                    is_degenerate_zero=is_basic and val == 0,
                    delta=(
                        make_formatted_number(deltas[(i, j)])
                        if (i, j) in deltas
                        else None
                    ),
                    cycle_sign=cycle_map.get((i, j)),
                    is_entering=(i, j) == entering,
                    is_leaving=(i, j) == leaving,
                )
            )
        grid.append(row_cells)
    return grid
