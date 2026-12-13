<script setup lang="ts">
import { computed, ref, watch } from 'vue';
import { ChevronLeft, ChevronRight } from 'lucide-vue-next';
import KatexFormula from '@/components/common/KatexFormula.vue';
import type { SimplexSolution } from '@/types/solver';

const props = defineProps<{
  solution: SimplexSolution;
}>();

const viewMode = ref<'stepper' | 'all'>('all');
const currentTabIdx = ref(0);

watch(
  () => props.solution,
  (sol) => {
    currentTabIdx.value = 0;
    viewMode.value = sol.tableaux.length > 3 ? 'stepper' : 'all';
  },
  { immediate: true },
);

const visibleTableaux = computed(() => {
  if (viewMode.value === 'all') return props.solution.tableaux;
  const tab = props.solution.tableaux[currentTabIdx.value];
  return tab ? [tab] : [];
});
</script>

<template>
  <div class="space-y-6">
    <!-- Final answer summary -->
    <section
      class="rounded-lg border border-surface-border border-l-4 bg-surface-card p-5 space-y-3"
      :style="{
        borderLeftColor:
          solution.status === 'optimal' ? 'var(--success-text)' : 'var(--danger-text)',
      }"
    >
      <div class="flex flex-wrap items-center justify-between gap-3 border-b border-surface-border pb-3">
        <div>
          <span class="text-xs font-medium uppercase tracking-wider text-surface-muted">
            Результат симплекс-метода
          </span>
          <h3 class="text-lg font-semibold mt-0.5 tabular-nums">
            {{
              solution.status === 'optimal'
                ? `Оптимум найден: F* = ${solution.optimal_value?.exact}`
                : solution.status === 'unbounded'
                  ? 'Целевая функция не ограничена'
                  : 'Система ограничений несовместна'
            }}
          </h3>
        </div>
        <span
          class="inline-flex items-center px-2.5 py-1 rounded text-xs font-medium border"
          :style="{
            backgroundColor:
              solution.status === 'optimal' ? 'var(--success-bg)' : 'var(--danger-bg)',
            color:
              solution.status === 'optimal' ? 'var(--success-text)' : 'var(--danger-text)',
            borderColor:
              solution.status === 'optimal' ? 'var(--success-border)' : 'var(--danger-border)',
          }"
        >
          {{
            solution.status === 'optimal'
              ? 'Оптимально'
              : solution.status === 'unbounded'
                ? 'Не ограничена'
                : 'Нет решений'
          }}
        </span>
      </div>

      <p class="text-sm text-surface-muted">{{ solution.summary }}</p>

      <div class="rounded-md border border-surface-border bg-surface-subtle px-4 py-2.5 overflow-x-auto">
        <KatexFormula :latex="solution.summary_latex" :display-mode="true" />
      </div>
    </section>

    <!-- Canonical form (collapsible if many equations) -->
    <details
      class="rounded-lg border border-surface-border bg-surface-card p-4"
      :open="solution.canonical_latex.length <= 6"
    >
      <summary class="cursor-pointer text-sm font-semibold select-none">
        Каноническая форма задачи ({{ solution.canonical_latex.length - 1 }} ограничений)
      </summary>
      <div class="mt-3 space-y-3">
        <ul class="space-y-1 text-sm text-surface-muted">
          <li v-for="(line, idx) in solution.canonical_description" :key="idx">
            {{ line }}
          </li>
        </ul>
        <div class="rounded-md border border-surface-border bg-surface-subtle p-3 space-y-1 overflow-x-auto text-sm">
          <div v-for="(eq, idx) in solution.canonical_latex" :key="idx">
            <KatexFormula :latex="eq" />
          </div>
        </div>
      </div>
    </details>

    <!-- Stepper controls -->
    <div class="flex flex-wrap items-center justify-between gap-3 rounded-lg border border-surface-border bg-surface-card px-4 py-3">
      <div class="flex flex-wrap items-center gap-2">
        <span class="text-xs font-medium text-surface-muted mr-1">Таблицы:</span>
        <div v-if="viewMode === 'stepper'" class="flex flex-wrap items-center gap-1">
          <button
            type="button"
            class="h-7 w-7 inline-flex items-center justify-center rounded border border-surface-border bg-surface-subtle disabled:opacity-40"
            :disabled="currentTabIdx === 0"
            aria-label="Предыдущая таблица"
            @click="currentTabIdx--"
          >
            <ChevronLeft class="w-3.5 h-3.5" />
          </button>
          <button
            v-for="(tab, idx) in solution.tableaux"
            :key="`${tab.phase}-${tab.iteration}`"
            type="button"
            class="h-7 min-w-[28px] px-2 text-xs font-mono rounded border transition-colors"
            :style="
              idx === currentTabIdx
                ? {
                    backgroundColor: 'var(--accent-bg)',
                    color: 'var(--accent-color)',
                    borderColor: 'var(--accent-border)',
                  }
                : undefined
            "
            :class="idx === currentTabIdx ? 'font-semibold' : 'border-surface-border bg-surface-subtle text-surface-muted hover:text-surface-text'"
            @click="currentTabIdx = idx"
          >
            {{ idx + 1 }}
          </button>
          <button
            type="button"
            class="h-7 w-7 inline-flex items-center justify-center rounded border border-surface-border bg-surface-subtle disabled:opacity-40"
            :disabled="currentTabIdx === solution.tableaux.length - 1"
            aria-label="Следующая таблица"
            @click="currentTabIdx++"
          >
            <ChevronRight class="w-3.5 h-3.5" />
          </button>
        </div>
        <span v-else class="text-xs font-mono text-surface-muted">
          Показаны все ({{ solution.tableaux.length }})
        </span>
      </div>

      <div
        class="inline-flex rounded-md border border-surface-border bg-surface-subtle p-0.5 text-xs"
        role="group"
        aria-label="Режим отображения таблиц"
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

    <!-- Simplex tableaux -->
    <section
      v-for="tab in visibleTableaux"
      :key="`${tab.phase}-${tab.iteration}`"
      class="rounded-lg border border-surface-border bg-surface-card p-5 space-y-4"
    >
      <div class="flex flex-wrap items-baseline justify-between gap-2">
        <h4 class="text-base font-semibold">{{ tab.title }}</h4>
        <span class="chip font-mono font-semibold tabular-nums">
          {{ tab.phase === 1 ? 'W' : 'F' }} = {{ tab.objective_value.exact }}
        </span>
      </div>

      <!-- Scannable pivot chips -->
      <div class="flex flex-wrap gap-2 text-xs">
        <span
          v-if="tab.pivot_col !== null && tab.pivot_row !== null"
          class="chip"
          :style="{
            backgroundColor: 'var(--accent-bg)',
            color: 'var(--accent-color)',
            borderColor: 'var(--accent-border)',
          }"
        >
          <span>Ввод:</span>
          <KatexFormula :latex="tab.var_names[tab.pivot_col]" />
        </span>
        <span
          v-if="tab.pivot_row !== null"
          class="chip"
          :style="{
            backgroundColor: 'var(--danger-bg)',
            color: 'var(--danger-text)',
            borderColor: 'var(--danger-border)',
          }"
        >
          <span>Вывод:</span>
          <KatexFormula :latex="tab.basis_names[tab.pivot_row]" />
        </span>
        <span v-if="tab.pivot_element" class="chip font-mono">
          Разрешающий = {{ tab.pivot_element.exact }}
        </span>
      </div>

      <p class="text-sm text-surface-muted">{{ tab.explanation }}</p>

      <div
        class="table-wrapper"
        tabindex="0"
        role="region"
        :aria-label="`Симплекс-таблица — ${tab.title}`"
      >
        <table class="w-full border-collapse text-xs sm:text-sm tabular-nums">
          <thead>
            <tr class="bg-surface-tableHead border-b border-surface-border">
              <th scope="col" class="px-3 py-2 text-left font-medium text-surface-muted border-r border-surface-border">
                Базис
              </th>
              <th scope="col" class="px-2.5 py-2 text-center font-medium text-surface-muted border-r border-surface-border">
                Cᵦ
              </th>
              <th
                v-for="(vName, j) in tab.var_names"
                :key="j"
                scope="col"
                class="px-2.5 py-2 text-center font-medium border-r border-surface-border min-w-[64px]"
                :style="{
                  backgroundColor: tab.pivot_col === j ? 'var(--accent-bg)' : undefined,
                }"
              >
                <KatexFormula :latex="vName" />
                <div class="text-[11px] font-mono text-surface-muted">
                  {{ tab.c_j[j]?.exact }}
                </div>
              </th>
              <th scope="col" class="px-3 py-2 text-center font-medium border-r border-surface-border">
                b
              </th>
              <th scope="col" class="px-3 py-2 text-center font-medium text-surface-muted">
                θ
              </th>
            </tr>
          </thead>
          <tbody>
            <tr
              v-for="(row, i) in tab.rows"
              :key="i"
              class="border-b border-surface-border"
              :class="tab.pivot_row !== i && i % 2 === 1 ? 'bg-surface-rowAlt' : ''"
              :style="{
                backgroundColor: tab.pivot_row === i ? 'var(--accent-bg)' : undefined,
              }"
            >
              <th
                scope="row"
                class="px-3 py-2 text-left font-medium bg-surface-subtle border-r border-surface-border sticky left-0"
              >
                <KatexFormula :latex="tab.basis_names[i]" />
              </th>
              <td class="px-2.5 py-2 text-center font-mono text-surface-muted border-r border-surface-border">
                {{ tab.c_b[i]?.exact }}
              </td>
              <td
                v-for="(val, j) in row"
                :key="j"
                class="px-2.5 py-2 text-center font-mono border-r border-surface-border"
                :style="{
                  fontWeight: tab.pivot_row === i && tab.pivot_col === j ? '700' : undefined,
                  color:
                    tab.pivot_row === i && tab.pivot_col === j ? 'var(--accent-color)' : undefined,
                  backgroundColor:
                    tab.pivot_col === j && tab.pivot_row !== i ? 'var(--accent-bg)' : undefined,
                }"
              >
                {{ val.exact }}
              </td>
              <td class="px-3 py-2 text-center font-mono font-medium border-r border-surface-border">
                {{ tab.rhs[i]?.exact }}
              </td>
              <td class="px-3 py-2 text-center font-mono text-surface-muted">
                {{ tab.ratios[i]?.exact ?? '—' }}
              </td>
            </tr>
            <tr class="bg-surface-tableHead">
              <th scope="row" colspan="2" class="px-3 py-2 text-left font-medium text-surface-muted border-r border-surface-border">
                Δⱼ = zⱼ − cⱼ
              </th>
              <td
                v-for="(d, j) in tab.deltas"
                :key="j"
                class="px-2.5 py-2 text-center font-mono font-medium border-r border-surface-border"
                :style="{
                  color: d.value < 0 ? 'var(--danger-text)' : undefined,
                }"
              >
                {{ d.exact }}
              </td>
              <td class="px-3 py-2 text-center font-mono font-semibold border-r border-surface-border">
                {{ tab.objective_value.exact }}
              </td>
              <td class="px-3 py-2 text-center text-surface-muted">—</td>
            </tr>
          </tbody>
        </table>
      </div>
    </section>
  </div>
</template>
