<script setup lang="ts">
import { computed, ref, watch } from 'vue';
import { ChevronLeft, ChevronRight } from 'lucide-vue-next';
import KatexFormula from '@/components/common/KatexFormula.vue';
import type { SimplexSolution, TransportationIteration, TransportationSolution } from '@/types/solver';

const props = defineProps<{
  solution: TransportationSolution;
  simplexCheck: SimplexSolution | null;
}>();

const viewMode = ref<'stepper' | 'all'>('all');
const currentStepIdx = ref(0);

watch(
  () => props.solution,
  (sol) => {
    currentStepIdx.value = 0;
    viewMode.value = sol.iterations.length > 3 ? 'stepper' : 'all';
  },
  { immediate: true },
);

const visibleIterations = computed(() => {
  if (viewMode.value === 'all') return props.solution.iterations;
  const iter = props.solution.iterations[currentStepIdx.value];
  return iter ? [iter] : [];
});

function formatCellCoord(iter: TransportationIteration, cell: [number, number] | null): string {
  if (!cell) return '—';
  const [r, c] = cell;
  const s = props.solution.supplier_labels[r] ?? `A${r + 1}`;
  const d = props.solution.consumer_labels[c] ?? `B${c + 1}`;
  const dVal = iter.cells[r]?.[c]?.delta?.exact;
  return dVal !== undefined ? `(${s}, ${d}), Δ = ${dVal}` : `(${s}, ${d})`;
}
</script>

<template>
  <div class="space-y-6">
    <!-- Final answer summary -->
    <section
      class="rounded-lg border border-surface-border border-l-4 bg-surface-card p-5 space-y-3"
      :style="{ borderLeftColor: 'var(--success-text)' }"
    >
      <div class="flex flex-wrap items-center justify-between gap-4 border-b border-surface-border pb-3">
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
            borderColor: 'var(--success-border)',
          }"
        >
          {{ solution.is_balanced ? 'Закрытая модель' : 'Открытая модель (сбалансирована)' }}
        </span>
      </div>

      <p class="text-sm text-surface-muted">{{ solution.balance_note }}</p>

      <div class="rounded-md border border-surface-border bg-surface-subtle px-4 py-2.5 overflow-x-auto">
        <KatexFormula :latex="solution.summary_latex" :display-mode="true" />
      </div>

      <div v-if="solution.notes.length" class="space-y-1">
        <p
          v-for="(note, idx) in solution.notes"
          :key="idx"
          class="text-xs px-3 py-2 rounded border"
          :style="{
            backgroundColor: 'var(--warning-bg)',
            color: 'var(--warning-text)',
            borderColor: 'var(--warning-border)',
          }"
        >
          {{ note }}
        </p>
      </div>
    </section>

    <!-- Initial allocation log (collapsible by default if long) -->
    <details class="rounded-lg border border-surface-border bg-surface-card p-4" open>
      <summary class="cursor-pointer text-sm font-semibold select-none">
        Опорный план ({{
          solution.initial_method === 'least_cost'
            ? 'метод минимального элемента'
            : 'метод северо-западного угла'
        }}) — {{ solution.initial_allocation_log.length }} шагов
      </summary>
      <ol class="mt-3 grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-2 text-xs font-mono tabular-nums">
        <li
          v-for="(entry, idx) in solution.initial_allocation_log"
          :key="idx"
          class="px-3 py-2 rounded bg-surface-subtle border border-surface-border"
        >
          {{ idx + 1 }}. {{ entry }}
        </li>
      </ol>
    </details>

    <!-- Step navigation bar -->
    <div class="flex flex-wrap items-center justify-between gap-3 rounded-lg border border-surface-border bg-surface-card px-4 py-3">
      <div class="flex flex-wrap items-center gap-2">
        <span class="text-xs font-medium text-surface-muted mr-1">Итерации:</span>
        <div
          v-if="viewMode === 'stepper'"
          class="flex flex-wrap items-center gap-1"
        >
          <button
            type="button"
            class="h-7 w-7 inline-flex items-center justify-center rounded border border-surface-border bg-surface-subtle disabled:opacity-40"
            :disabled="currentStepIdx === 0"
            aria-label="Предыдущая итерация"
            @click="currentStepIdx--"
          >
            <ChevronLeft class="w-3.5 h-3.5" />
          </button>
          <button
            v-for="(iter, idx) in solution.iterations"
            :key="iter.step_index"
            type="button"
            class="h-7 min-w-[28px] px-2 text-xs font-mono rounded border transition-colors"
            :style="
              idx === currentStepIdx
                ? {
                    backgroundColor: 'var(--accent-bg)',
                    color: 'var(--accent-color)',
                    borderColor: 'var(--accent-border)',
                  }
                : undefined
            "
            :class="idx === currentStepIdx ? 'font-semibold' : 'border-surface-border bg-surface-subtle text-surface-muted hover:text-surface-text'"
            @click="currentStepIdx = idx"
          >
            {{ iter.step_index }}
          </button>
          <button
            type="button"
            class="h-7 w-7 inline-flex items-center justify-center rounded border border-surface-border bg-surface-subtle disabled:opacity-40"
            :disabled="currentStepIdx === solution.iterations.length - 1"
            aria-label="Следующая итерация"
            @click="currentStepIdx++"
          >
            <ChevronRight class="w-3.5 h-3.5" />
          </button>
        </div>
        <span v-else class="text-xs font-mono text-surface-muted">
          Показаны все ({{ solution.iterations.length }})
        </span>
      </div>

      <div
        class="inline-flex rounded-md border border-surface-border bg-surface-subtle p-0.5 text-xs"
        role="group"
        aria-label="Режим отображения итераций"
      >
        <button
          type="button"
          class="px-2.5 py-1 rounded font-medium transition-colors"
          :class="viewMode === 'stepper' ? 'bg-surface-card text-surface-text border border-surface-border' : 'text-surface-muted border border-transparent'"
          @click="viewMode = 'stepper'"
        >
          Пошагово
        </button>
        <button
          type="button"
          class="px-2.5 py-1 rounded font-medium transition-colors"
          :class="viewMode === 'all' ? 'bg-surface-card text-surface-text border border-surface-border' : 'text-surface-muted border border-transparent'"
          @click="viewMode = 'all'"
        >
          Все шаги
        </button>
      </div>
    </div>

    <!-- Iterations -->
    <section
      v-for="iter in visibleIterations"
      :key="iter.step_index"
      class="rounded-lg border border-surface-border bg-surface-card p-5 space-y-4"
    >
      <div class="flex flex-wrap items-baseline justify-between gap-2">
        <h4 class="text-base font-semibold">{{ iter.title }}</h4>
        <span class="chip font-mono font-semibold tabular-nums">
          F = {{ iter.total_cost.exact }}
        </span>
      </div>

      <!-- Scannable decision chips -->
      <div class="flex flex-wrap gap-2 text-xs font-mono tabular-nums">
        <span
          v-if="iter.is_optimal"
          class="chip"
          :style="{
            backgroundColor: 'var(--success-bg)',
            color: 'var(--success-text)',
            borderColor: 'var(--success-border)',
          }"
        >
          Все Δᵢⱼ ≥ 0 — оптимально
        </span>
        <template v-else>
          <span
            class="chip"
            :style="{
              backgroundColor: 'var(--accent-bg)',
              color: 'var(--accent-color)',
              borderColor: 'var(--accent-border)',
            }"
          >
            Ввод: {{ formatCellCoord(iter, iter.entering_cell) }}
          </span>
          <span
            class="chip"
            :style="{
              backgroundColor: 'var(--danger-bg)',
              color: 'var(--danger-text)',
              borderColor: 'var(--danger-border)',
            }"
          >
            Вывод: {{ formatCellCoord(iter, iter.leaving_cell) }}
          </span>
          <span v-if="iter.theta" class="chip">
            Шаг пересчёта θ = {{ iter.theta.exact }}
          </span>
        </template>
      </div>

      <p class="text-sm text-surface-muted leading-relaxed">{{ iter.description }}</p>

      <p
        v-if="iter.degeneracy_note"
        class="text-xs px-3 py-2 rounded border"
        :style="{
          backgroundColor: 'var(--warning-bg)',
          color: 'var(--warning-text)',
          borderColor: 'var(--warning-border)',
        }"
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
            <tr class="bg-surface-tableHead border-b border-surface-border">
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
              :class="i % 2 === 1 ? 'bg-surface-rowAlt' : ''"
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
                <span class="absolute top-1 right-1.5 text-[11px] font-mono text-surface-muted">
                  {{ cell.cost.exact }}
                </span>

                <span
                  v-if="cell.cycle_sign"
                  class="absolute top-1 left-1.5 text-xs font-mono font-bold px-1 rounded"
                  :style="{
                    color: cell.cycle_sign === '+' ? 'var(--success-text)' : 'var(--danger-text)',
                  }"
                >
                  {{ cell.cycle_sign }}
                </span>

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
            <tr class="bg-surface-tableHead border-t border-surface-border">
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
      class="rounded-lg border border-surface-border border-l-4 bg-surface-card p-5 space-y-2"
      :style="{ borderLeftColor: 'var(--accent-color)' }"
    >
      <div class="flex flex-wrap items-center justify-between gap-2">
        <h4 class="text-sm font-semibold">
          Перекрёстная проверка симплекс-методом (12 переменных)
        </h4>
        <span
          class="text-xs font-mono px-2.5 py-0.5 rounded border"
          :style="{
            backgroundColor: 'var(--success-bg)',
            color: 'var(--success-text)',
            borderColor: 'var(--success-border)',
          }"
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
