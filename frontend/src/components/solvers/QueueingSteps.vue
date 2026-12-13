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
    <section
      class="rounded-lg border border-surface-border border-l-4 bg-surface-card p-5 space-y-4"
      :style="{ borderLeftColor: 'var(--accent-color)' }"
    >
      <div class="flex flex-wrap items-center justify-between gap-3 border-b border-surface-border pb-3">
        <div>
          <span class="text-xs font-medium uppercase tracking-wider text-surface-muted">
            Классификация Кендалла
          </span>
          <h3 class="text-lg font-semibold mt-0.5">{{ solution.model_title }}</h3>
        </div>
        <span
          class="text-xs font-mono px-2.5 py-1 rounded border"
          :style="{
            backgroundColor: 'var(--accent-bg)',
            color: 'var(--accent-color)',
            borderColor: 'var(--accent-border)',
          }"
        >
          ρ = {{ solution.load_factor.exact }} ({{ solution.load_factor.value }})
        </span>
      </div>

      <div class="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-5 gap-3 tabular-nums">
        <div class="rounded-md border border-surface-border border-t-2 bg-surface-subtle p-3" :style="{ borderTopColor: 'var(--accent-color)' }">
          <div class="text-xs text-surface-muted">Вероятность простоя p₀</div>
          <div class="text-base font-mono font-semibold mt-1">
            {{ solution.idle_probability.exact }}
          </div>
          <div class="text-xs font-mono text-surface-muted">
            ≈ {{ solution.idle_probability.value }}
          </div>
        </div>
        <div class="rounded-md border border-surface-border border-t-2 bg-surface-subtle p-3" :style="{ borderTopColor: 'var(--danger-text)' }">
          <div class="text-xs text-surface-muted">Вероятность отказа p_отк</div>
          <div class="text-base font-mono font-semibold mt-1">
            {{ solution.refusal_probability.exact }}
          </div>
          <div class="text-xs font-mono text-surface-muted">
            ≈ {{ solution.refusal_probability.value }}
          </div>
        </div>
        <div class="rounded-md border border-surface-border border-t-2 bg-surface-subtle p-3" :style="{ borderTopColor: 'var(--success-text)' }">
          <div class="text-xs text-surface-muted">Отн. пропускная Q</div>
          <div class="text-base font-mono font-semibold mt-1">
            {{ solution.relative_throughput.exact }}
          </div>
          <div class="text-xs font-mono text-surface-muted">
            ≈ {{ solution.relative_throughput.value }}
          </div>
        </div>
        <div class="rounded-md border border-surface-border border-t-2 bg-surface-subtle p-3" :style="{ borderTopColor: 'var(--success-text)' }">
          <div class="text-xs text-surface-muted">Абс. пропускная A</div>
          <div class="text-base font-mono font-semibold mt-1">
            {{ solution.absolute_throughput.exact }}
          </div>
          <div class="text-xs font-mono text-surface-muted">
            ≈ {{ solution.absolute_throughput.value }}
          </div>
        </div>
        <div class="rounded-md border border-surface-border border-t-2 bg-surface-subtle p-3" :style="{ borderTopColor: 'var(--warning-text)' }">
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
        <div class="rounded-md border border-surface-border bg-surface-rowAlt p-3">
          <div class="text-xs text-surface-muted">Вероятность очереди P_оч</div>
          <div class="text-sm font-mono font-semibold mt-1">{{ solution.queue_probability?.value }}</div>
        </div>
        <div class="rounded-md border border-surface-border bg-surface-rowAlt p-3">
          <div class="text-xs text-surface-muted">Ср. длина очереди L_оч</div>
          <div class="text-sm font-mono font-semibold mt-1">{{ solution.avg_queue_length.value }}</div>
        </div>
        <div class="rounded-md border border-surface-border bg-surface-rowAlt p-3">
          <div class="text-xs text-surface-muted">Ср. время в очереди T_оч</div>
          <div class="text-sm font-mono font-semibold mt-1">{{ solution.avg_queue_time?.value }}</div>
        </div>
        <div class="rounded-md border border-surface-border bg-surface-rowAlt p-3">
          <div class="text-xs text-surface-muted">Ср. время в системе T_с</div>
          <div class="text-sm font-mono font-semibold mt-1">{{ solution.avg_system_time?.value }}</div>
        </div>
      </div>

      <div class="rounded-md border border-surface-border bg-surface-subtle px-4 py-2.5 overflow-x-auto">
        <KatexFormula :latex="solution.summary_latex" :display-mode="true" />
      </div>
    </section>

    <!-- State probabilities distribution -->
    <section class="rounded-lg border border-surface-border bg-surface-card p-5 space-y-3">
      <h4 class="text-sm font-semibold">Финальные вероятности состояний СМО</h4>
      <div class="space-y-2.5">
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
        class="rounded-lg border border-surface-border bg-surface-card p-4 space-y-2.5"
      >
        <div class="flex items-center gap-2.5">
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
          <div class="text-sm font-semibold">{{ step.title }}</div>
        </div>
        <p class="text-xs text-surface-muted">{{ step.description }}</p>
        <div class="rounded border border-surface-border bg-surface-subtle p-2.5 overflow-x-auto text-sm">
          <KatexFormula :latex="step.formula_latex" :display-mode="true" />
        </div>
        <div class="text-xs font-mono text-surface-muted">{{ step.result_text }}</div>
      </div>
    </section>

    <!-- Control questions (spacious 2-col card grid) -->
    <section class="rounded-lg border border-surface-border bg-surface-card p-5 space-y-4">
      <h4 class="text-sm font-semibold">Ответы на контрольные вопросы</h4>
      <div class="grid grid-cols-1 md:grid-cols-2 gap-3">
        <article
          v-for="ans in solution.control_questions"
          :key="ans.number"
          class="rounded-md border border-surface-border bg-surface-subtle p-3.5 space-y-2 tabular-nums"
        >
          <div class="flex items-start justify-between gap-3">
            <div class="flex items-center gap-2">
              <span class="text-xs font-mono font-semibold text-surface-muted">
                0{{ ans.number }}
              </span>
              <h5 class="text-sm font-medium leading-snug">{{ ans.question }}</h5>
            </div>
            <span class="chip font-mono shrink-0">
              <KatexFormula :latex="ans.symbol" />
            </span>
          </div>

          <div class="flex items-baseline gap-2 pt-0.5">
            <span class="text-base font-mono font-semibold">{{ ans.value.exact }}</span>
            <span class="text-xs font-mono text-surface-muted">≈ {{ ans.value.value }}</span>
          </div>

          <p class="text-xs text-surface-muted leading-relaxed">{{ ans.explanation }}</p>
        </article>
      </div>
    </section>
  </div>
</template>
