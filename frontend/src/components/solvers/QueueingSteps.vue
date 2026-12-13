<script setup lang="ts">
import KatexFormula from '@/components/common/KatexFormula.vue';
import type { QueueingSolution } from '@/types/solver';

defineProps<{
  solution: QueueingSolution;
}>();
</script>

<template>
  <div class="space-y-6">
    <!-- Header & KPI grid -->
    <section class="rounded-lg border border-surface-border bg-surface-card p-5 space-y-4">
      <div class="flex flex-wrap items-center justify-between gap-3 border-b border-surface-border pb-3">
        <div>
          <span class="text-xs font-medium uppercase tracking-wider text-surface-muted">
            Классификация Кендалла
          </span>
          <h3 class="text-lg font-semibold mt-0.5">{{ solution.model_title }}</h3>
        </div>
        <span class="text-xs font-mono px-2.5 py-1 rounded border border-surface-border bg-surface-subtle">
          ρ = {{ solution.load_factor.exact }} ({{ solution.load_factor.value }})
        </span>
      </div>

      <div class="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-5 gap-3 tabular-nums">
        <div class="rounded-md border border-surface-border bg-surface-subtle p-3">
          <div class="text-xs text-surface-muted">Вероятность простоя p₀</div>
          <div class="text-base font-mono font-semibold mt-1">
            {{ solution.idle_probability.exact }}
          </div>
          <div class="text-xs font-mono text-surface-muted">
            ≈ {{ solution.idle_probability.value }}
          </div>
        </div>
        <div class="rounded-md border border-surface-border bg-surface-subtle p-3">
          <div class="text-xs text-surface-muted">Вероятность отказа p_отк</div>
          <div class="text-base font-mono font-semibold mt-1">
            {{ solution.refusal_probability.exact }}
          </div>
          <div class="text-xs font-mono text-surface-muted">
            ≈ {{ solution.refusal_probability.value }}
          </div>
        </div>
        <div class="rounded-md border border-surface-border bg-surface-subtle p-3">
          <div class="text-xs text-surface-muted">Отн. пропускная Q</div>
          <div class="text-base font-mono font-semibold mt-1">
            {{ solution.relative_throughput.exact }}
          </div>
          <div class="text-xs font-mono text-surface-muted">
            ≈ {{ solution.relative_throughput.value }}
          </div>
        </div>
        <div class="rounded-md border border-surface-border bg-surface-subtle p-3">
          <div class="text-xs text-surface-muted">Абс. пропускная A</div>
          <div class="text-base font-mono font-semibold mt-1">
            {{ solution.absolute_throughput.exact }}
          </div>
          <div class="text-xs font-mono text-surface-muted">
            ≈ {{ solution.absolute_throughput.value }}
          </div>
        </div>
        <div class="rounded-md border border-surface-border bg-surface-subtle p-3">
          <div class="text-xs text-surface-muted">Ср. занято каналов k̄</div>
          <div class="text-base font-mono font-semibold mt-1">
            {{ solution.avg_busy_channels.exact }}
          </div>
          <div class="text-xs font-mono text-surface-muted">
            из {{ solution.channels }} ({{ (solution.channel_utilization.value * 100).toFixed(1) }}%)
          </div>
        </div>
      </div>

      <div
        v-if="solution.avg_queue_length"
        class="grid grid-cols-2 sm:grid-cols-4 gap-3 tabular-nums pt-1"
      >
        <div class="rounded-md border border-surface-border p-3">
          <div class="text-xs text-surface-muted">Вероятность очереди P_оч</div>
          <div class="text-sm font-mono font-semibold mt-1">{{ solution.queue_probability?.value }}</div>
        </div>
        <div class="rounded-md border border-surface-border p-3">
          <div class="text-xs text-surface-muted">Ср. длина очереди L_оч</div>
          <div class="text-sm font-mono font-semibold mt-1">{{ solution.avg_queue_length.value }}</div>
        </div>
        <div class="rounded-md border border-surface-border p-3">
          <div class="text-xs text-surface-muted">Ср. время в очереди T_оч</div>
          <div class="text-sm font-mono font-semibold mt-1">{{ solution.avg_queue_time?.value }}</div>
        </div>
        <div class="rounded-md border border-surface-border p-3">
          <div class="text-xs text-surface-muted">Ср. время в системе T_с</div>
          <div class="text-sm font-mono font-semibold mt-1">{{ solution.avg_system_time?.value }}</div>
        </div>
      </div>

      <div class="rounded-md bg-surface-subtle p-3 overflow-x-auto">
        <KatexFormula :latex="solution.summary_latex" :display-mode="true" />
      </div>
    </section>

    <!-- State probabilities distribution -->
    <section class="rounded-lg border border-surface-border bg-surface-card p-5 space-y-3">
      <h4 class="text-sm font-semibold">Финальные вероятности состояний СМО</h4>
      <div class="space-y-2">
        <div
          v-for="item in solution.state_probabilities"
          :key="item.state"
          class="grid grid-cols-12 items-center gap-3 text-xs tabular-nums"
        >
          <div class="col-span-5 sm:col-span-4 font-medium truncate" :title="item.label">
            {{ item.label }}
          </div>
          <div class="col-span-4 sm:col-span-5 h-2.5 rounded bg-surface-subtle overflow-hidden">
            <div
              class="h-full bg-surface-accent"
              :style="{ width: `${Math.min(item.percent, 100)}%` }"
            />
          </div>
          <div class="col-span-3 text-right font-mono">
            {{ item.probability.exact }} ({{ item.percent.toFixed(2) }}%)
          </div>
        </div>
      </div>
    </section>

    <!-- Step-by-step calculations -->
    <section class="space-y-3">
      <h4 class="text-sm font-semibold">Подробный ход расчёта</h4>
      <div
        v-for="(step, idx) in solution.steps"
        :key="idx"
        class="rounded-lg border border-surface-border bg-surface-card p-4 space-y-2"
      >
        <div class="text-sm font-semibold">{{ step.title }}</div>
        <p class="text-xs text-surface-muted">{{ step.description }}</p>
        <div class="rounded bg-surface-subtle p-2.5 overflow-x-auto text-sm">
          <KatexFormula :latex="step.formula_latex" :display-mode="true" />
        </div>
        <div class="text-xs font-mono text-surface-muted">{{ step.result_text }}</div>
      </div>
    </section>

    <!-- Control questions -->
    <section class="rounded-lg border border-surface-border bg-surface-card p-5 space-y-3">
      <h4 class="text-sm font-semibold">Ответы на контрольные вопросы</h4>
      <div class="table-wrapper" tabindex="0" role="region" aria-label="Контрольные вопросы по СМО">
        <table class="w-full border-collapse text-sm tabular-nums">
          <thead>
            <tr class="bg-surface-subtle border-b border-surface-border">
              <th scope="col" class="px-3 py-2 text-left font-medium text-surface-muted w-10">№</th>
              <th scope="col" class="px-3 py-2 text-left font-medium text-surface-muted">Показатель</th>
              <th scope="col" class="px-3 py-2 text-center font-medium text-surface-muted">Обозн.</th>
              <th scope="col" class="px-3 py-2 text-right font-medium text-surface-muted">Точное / Десят.</th>
              <th scope="col" class="px-3 py-2 text-left font-medium text-surface-muted">Пояснение</th>
            </tr>
          </thead>
          <tbody>
            <tr
              v-for="ans in solution.control_questions"
              :key="ans.number"
              class="border-b border-surface-border last:border-b-0"
            >
              <th scope="row" class="px-3 py-2.5 text-left font-mono text-surface-muted">
                {{ ans.number }}
              </th>
              <td class="px-3 py-2.5 font-medium">{{ ans.question }}</td>
              <td class="px-3 py-2.5 text-center">
                <KatexFormula :latex="ans.symbol" />
              </td>
              <td class="px-3 py-2.5 text-right font-mono">
                <div>{{ ans.value.exact }}</div>
                <div class="text-xs text-surface-muted">≈ {{ ans.value.value }}</div>
              </td>
              <td class="px-3 py-2.5 text-xs text-surface-muted">{{ ans.explanation }}</td>
            </tr>
          </tbody>
        </table>
      </div>
    </section>
  </div>
</template>
