<script setup lang="ts">
import KatexFormula from '@/components/common/KatexFormula.vue';
import type { SimplexSolution } from '@/types/solver';

defineProps<{
  solution: SimplexSolution;
}>();
</script>

<template>
  <div class="space-y-6">
    <!-- Final answer summary -->
    <section class="rounded-lg border border-surface-border bg-surface-card p-5 space-y-3">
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
          class="inline-flex items-center px-2.5 py-1 rounded text-xs font-medium border border-surface-border"
          :style="{
            backgroundColor:
              solution.status === 'optimal' ? 'var(--success-bg)' : 'var(--danger-bg)',
            color:
              solution.status === 'optimal' ? 'var(--success-text)' : 'var(--danger-text)',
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

      <div class="rounded-md bg-surface-subtle p-3 overflow-x-auto">
        <KatexFormula :latex="solution.summary_latex" :display-mode="true" />
      </div>
    </section>

    <!-- Canonical form -->
    <section class="rounded-lg border border-surface-border bg-surface-card p-5 space-y-3">
      <h4 class="text-sm font-semibold">Приведение к каноническому виду</h4>
      <ul class="space-y-1 text-sm text-surface-muted">
        <li v-for="(line, idx) in solution.canonical_description" :key="idx">
          {{ line }}
        </li>
      </ul>
      <div class="rounded-md bg-surface-subtle p-3 space-y-1 overflow-x-auto text-sm">
        <div v-for="(eq, idx) in solution.canonical_latex" :key="idx">
          <KatexFormula :latex="eq" />
        </div>
      </div>
    </section>

    <!-- Simplex tableaux -->
    <section
      v-for="tab in solution.tableaux"
      :key="`${tab.phase}-${tab.iteration}`"
      class="rounded-lg border border-surface-border bg-surface-card p-5 space-y-4"
    >
      <div class="flex flex-wrap items-baseline justify-between gap-2">
        <h4 class="text-base font-semibold">{{ tab.title }}</h4>
        <span class="text-sm font-mono tabular-nums text-surface-muted">
          {{ tab.phase === 1 ? 'W' : 'F' }} = {{ tab.objective_value.exact }}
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
            <tr class="bg-surface-subtle border-b border-surface-border">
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
            <tr class="bg-surface-subtle">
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
