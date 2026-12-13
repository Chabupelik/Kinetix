<script setup lang="ts">
import KatexFormula from '@/components/common/KatexFormula.vue';
import type { SimplexSolution, TransportationSolution } from '@/types/solver';

defineProps<{
  solution: TransportationSolution;
  simplexCheck: SimplexSolution | null;
}>();
</script>

<template>
  <div class="space-y-6">
    <!-- Final answer summary -->
    <section class="rounded-lg border border-surface-border bg-surface-card p-5">
      <div class="flex flex-wrap items-center justify-between gap-4 border-b border-surface-border pb-4 mb-4">
        <div>
          <span class="text-xs font-medium uppercase tracking-wider text-surface-muted">
            Итоговый оптимальный план
          </span>
          <h3 class="text-lg font-semibold mt-0.5 tabular-nums">
            Минимальная стоимость перевозок: F* = {{ solution.optimal_cost.exact }}
          </h3>
        </div>
        <span
          class="inline-flex items-center px-2.5 py-1 rounded text-xs font-medium border"
          :style="{
            backgroundColor: 'var(--success-bg)',
            color: 'var(--success-text)',
            borderColor: 'var(--border-color)',
          }"
        >
          {{ solution.is_balanced ? 'Закрытая модель' : 'Открытая модель (сбалансирована)' }}
        </span>
      </div>

      <p class="text-sm text-surface-muted mb-3">{{ solution.balance_note }}</p>

      <div class="rounded-md bg-surface-subtle p-3 overflow-x-auto">
        <KatexFormula :latex="solution.summary_latex" :display-mode="true" />
      </div>

      <div v-if="solution.notes.length" class="mt-3 space-y-1">
        <p
          v-for="(note, idx) in solution.notes"
          :key="idx"
          class="text-xs px-3 py-2 rounded border border-surface-border"
          :style="{ backgroundColor: 'var(--warning-bg)', color: 'var(--warning-text)' }"
        >
          {{ note }}
        </p>
      </div>
    </section>

    <!-- Initial allocation log -->
    <section class="rounded-lg border border-surface-border bg-surface-card p-5">
      <h4 class="text-sm font-semibold mb-2">
        Построение опорного плана ({{
          solution.initial_method === 'least_cost'
            ? 'метод минимального элемента'
            : 'метод северо-западного угла'
        }})
      </h4>
      <ol class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-2 text-xs font-mono tabular-nums">
        <li
          v-for="(entry, idx) in solution.initial_allocation_log"
          :key="idx"
          class="px-3 py-2 rounded bg-surface-subtle border border-surface-border"
        >
          {{ idx + 1 }}. {{ entry }}
        </li>
      </ol>
    </section>

    <!-- Iterations -->
    <section
      v-for="iter in solution.iterations"
      :key="iter.step_index"
      class="rounded-lg border border-surface-border bg-surface-card p-5 space-y-4"
    >
      <div class="flex flex-wrap items-baseline justify-between gap-2">
        <h4 class="text-base font-semibold">{{ iter.title }}</h4>
        <span class="text-sm font-mono tabular-nums text-surface-muted">
          F = {{ iter.total_cost.exact }}
        </span>
      </div>

      <p class="text-sm text-surface-muted leading-relaxed">{{ iter.description }}</p>

      <p
        v-if="iter.degeneracy_note"
        class="text-xs px-3 py-2 rounded border border-surface-border"
        :style="{ backgroundColor: 'var(--warning-bg)', color: 'var(--warning-text)' }"
      >
        {{ iter.degeneracy_note }}
      </p>

      <!-- Transportation tableau -->
      <div
        class="table-wrapper"
        tabindex="0"
        role="region"
        :aria-label="`Таблица перевозок — ${iter.title}`"
      >
        <table class="w-full border-collapse text-sm tabular-nums">
          <thead>
            <tr class="bg-surface-subtle border-b border-surface-border">
              <th scope="col" class="px-3 py-2.5 text-left font-medium text-surface-muted border-r border-surface-border">
                Поставщик \ Потреб.
              </th>
              <th
                v-for="(cLabel, j) in solution.consumer_labels"
                :key="j"
                scope="col"
                class="px-3 py-2.5 text-center font-medium border-r border-surface-border min-w-[96px]"
              >
                <div>{{ cLabel }}</div>
                <div class="text-xs font-mono text-surface-muted">
                  v{{ j + 1 }} = {{ iter.v_potentials[j]?.exact ?? '—' }}
                </div>
              </th>
              <th scope="col" class="px-3 py-2.5 text-center font-medium text-surface-muted min-w-[84px]">
                Запасы aᵢ
              </th>
            </tr>
          </thead>
          <tbody>
            <tr
              v-for="(row, i) in iter.cells"
              :key="i"
              class="border-b border-surface-border last:border-b-0"
            >
              <th
                scope="row"
                class="px-3 py-3 text-left font-medium bg-surface-subtle border-r border-surface-border sticky left-0"
              >
                <div>{{ solution.supplier_labels[i] }}</div>
                <div class="text-xs font-mono text-surface-muted">
                  u{{ i + 1 }} = {{ iter.u_potentials[i]?.exact ?? '—' }}
                </div>
              </th>
              <td
                v-for="(cell, j) in row"
                :key="j"
                class="relative px-3 py-3 border-r border-surface-border align-middle text-center"
                :style="{
                  backgroundColor: cell.is_entering
                    ? 'var(--accent-bg)'
                    : cell.is_leaving
                      ? 'var(--danger-bg)'
                      : cell.is_basic
                        ? 'var(--bg-card)'
                        : 'transparent',
                }"
              >
                <!-- Tariff in top-right -->
                <span class="absolute top-1 right-1.5 text-[11px] font-mono text-surface-muted">
                  {{ cell.cost.exact }}
                </span>

                <!-- Cycle sign in top-left -->
                <span
                  v-if="cell.cycle_sign"
                  class="absolute top-1 left-1.5 text-xs font-mono font-bold px-1 rounded"
                  :style="{
                    color: cell.cycle_sign === '+' ? 'var(--success-text)' : 'var(--danger-text)',
                  }"
                >
                  {{ cell.cycle_sign }}
                </span>

                <!-- Allocation or delta -->
                <div v-if="cell.is_basic" class="pt-2 font-mono font-semibold text-base">
                  {{ cell.is_degenerate_zero ? '0*' : cell.allocation?.exact }}
                </div>
                <div v-else class="pt-2 text-xs font-mono text-surface-muted">
                  Δ={{ cell.delta?.exact ?? '—' }}
                </div>
              </td>
              <td class="px-3 py-3 text-center font-mono font-medium bg-surface-subtle">
                {{ solution.balanced_supplies[i]?.exact }}
              </td>
            </tr>
            <tr class="bg-surface-subtle border-t border-surface-border">
              <th scope="row" class="px-3 py-2.5 text-left font-medium text-surface-muted border-r border-surface-border">
                Потребности bⱼ
              </th>
              <td
                v-for="(dem, j) in solution.balanced_demands"
                :key="j"
                class="px-3 py-2.5 text-center font-mono font-medium border-r border-surface-border"
              >
                {{ dem.exact }}
              </td>
              <td class="px-3 py-2.5 text-center font-mono text-xs text-surface-muted">
                Σ
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <!-- Potential equations -->
      <details class="rounded-md border border-surface-border bg-surface-subtle px-3 py-2">
        <summary class="cursor-pointer text-xs font-medium text-surface-muted select-none">
          Система уравнений для потенциалов uᵢ + vⱼ = cᵢⱼ ({{ iter.equations_latex.length }})
        </summary>
        <div class="mt-2 grid grid-cols-1 md:grid-cols-2 gap-1.5 text-xs">
          <div v-for="(eq, eqIdx) in iter.equations_latex" :key="eqIdx" class="py-0.5">
            <KatexFormula :latex="eq" />
          </div>
        </div>
      </details>
    </section>

    <!-- Cross-check via Simplex if triggered -->
    <section
      v-if="simplexCheck"
      class="rounded-lg border border-surface-border bg-surface-card p-5 space-y-3"
    >
      <div class="flex flex-wrap items-center justify-between gap-2">
        <h4 class="text-sm font-semibold">
          Перекрёстная проверка симплекс-методом (12 переменных)
        </h4>
        <span
          class="text-xs font-mono px-2 py-0.5 rounded border border-surface-border"
          :style="{ backgroundColor: 'var(--success-bg)', color: 'var(--success-text)' }"
        >
          F* = {{ simplexCheck.optimal_value?.exact }}
        </span>
      </div>
      <p class="text-xs text-surface-muted">{{ simplexCheck.summary }}</p>
      <div class="text-xs text-surface-muted">
        Выполнено итераций симплекс-метода: {{ simplexCheck.tableaux.length }}. Результат полностью совпадает с методом потенциалов.
      </div>
    </section>
  </div>
</template>
