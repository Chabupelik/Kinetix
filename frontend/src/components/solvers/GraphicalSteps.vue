<script setup lang="ts">
import KatexFormula from '@/components/common/KatexFormula.vue';
import GraphicalPlot from '@/components/solvers/GraphicalPlot.vue';
import type { GraphicalSolution } from '@/types/solver';

defineProps<{
  solution: GraphicalSolution;
}>();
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
            Результат графического метода
          </span>
          <h3 class="text-lg font-semibold mt-0.5 tabular-nums">
            {{
              solution.status === 'optimal'
                ? `F* = ${solution.optimal_value?.exact}`
                : solution.status === 'unbounded'
                  ? 'Целевая функция не ограничена'
                  : 'ОДР пуста'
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
              ? solution.multiple_optima
                ? 'Множество оптимумов'
                : 'Уникальный оптимум'
              : solution.status === 'unbounded'
                ? 'Не ограничена'
                : 'Несовместна'
          }}
        </span>
      </div>

      <p class="text-sm text-surface-muted">{{ solution.summary }}</p>

      <div class="rounded-md border border-surface-border bg-surface-subtle px-4 py-2.5 overflow-x-auto">
        <KatexFormula :latex="solution.summary_latex" :display-mode="true" />
      </div>
    </section>

    <!-- Plot + vertex table -->
    <div class="grid grid-cols-1 lg:grid-cols-12 gap-6 items-start">
      <div class="lg:col-span-7">
        <GraphicalPlot :plot="solution.plot" />
      </div>

      <div class="lg:col-span-5 space-y-4">
        <section
          v-if="solution.plot.vertices.length"
          class="rounded-lg border border-surface-border bg-surface-card p-4"
        >
          <h4 class="text-sm font-semibold mb-3">Угловые точки и значения F(x₁, x₂)</h4>
          <div class="table-wrapper" tabindex="0" role="region" aria-label="Таблица угловых точек">
            <table class="w-full border-collapse text-sm tabular-nums">
              <thead>
                <tr class="bg-surface-tableHead border-b border-surface-border">
                  <th scope="col" class="px-3 py-2 text-left font-medium text-surface-muted">Точка</th>
                  <th scope="col" class="px-3 py-2 text-center font-medium text-surface-muted">x₁</th>
                  <th scope="col" class="px-3 py-2 text-center font-medium text-surface-muted">x₂</th>
                  <th scope="col" class="px-3 py-2 text-right font-medium text-surface-muted">F</th>
                </tr>
              </thead>
              <tbody>
                <tr
                  v-for="(v, idx) in solution.plot.vertices"
                  :key="v.label"
                  class="border-b border-surface-border last:border-b-0"
                  :class="!v.is_optimal && idx % 2 === 1 ? 'bg-surface-rowAlt' : ''"
                  :style="{
                    backgroundColor: v.is_optimal ? 'var(--success-bg)' : undefined,
                  }"
                >
                  <th scope="row" class="px-3 py-2 text-left font-semibold">
                    {{ v.label }}
                  </th>
                  <td class="px-3 py-2 text-center font-mono">{{ v.x1.exact }}</td>
                  <td class="px-3 py-2 text-center font-mono">{{ v.x2.exact }}</td>
                  <td class="px-3 py-2 text-right font-mono font-semibold">
                    {{ v.objective_value.exact }}
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
        </section>

        <section
          v-for="(step, idx) in solution.steps"
          :key="idx"
          class="rounded-lg border border-surface-border bg-surface-card p-4 space-y-2"
        >
          <div class="flex items-center gap-2">
            <span
              class="inline-flex items-center justify-center w-6 h-6 rounded text-[11px] font-mono font-semibold border"
              :style="{
                backgroundColor: 'var(--accent-bg)',
                color: 'var(--accent-color)',
                borderColor: 'var(--accent-border)',
              }"
            >
              0{{ idx + 1 }}
            </span>
            <h4 class="text-sm font-semibold">{{ step.title }}</h4>
          </div>
          <p class="text-xs text-surface-muted">{{ step.description }}</p>
          <div
            v-if="step.latex.length"
            class="rounded border border-surface-border bg-surface-subtle p-2.5 space-y-1 text-xs overflow-x-auto"
          >
            <div v-for="(tex, tIdx) in step.latex" :key="tIdx">
              <KatexFormula :latex="tex" />
            </div>
          </div>
        </section>
      </div>
    </div>
  </div>
</template>
