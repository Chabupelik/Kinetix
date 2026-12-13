<script setup lang="ts">
import { computed, onMounted, ref, watch } from 'vue';
import { Play, Plus, Trash2 } from 'lucide-vue-next';
import { useSolverStore } from '@/stores/solver';
import KatexFormula from '@/components/common/KatexFormula.vue';
import GraphicalSteps from '@/components/solvers/GraphicalSteps.vue';
import type { GraphicalConstraint, GraphicalRequest } from '@/types/solver';

const store = useSolverStore();

const sense = ref<'max' | 'min'>('max');
const c1 = ref(4);
const c2 = ref(3);
const nonNegX1 = ref(true);
const nonNegX2 = ref(true);
const constraints = ref<GraphicalConstraint[]>([
  { a1: 2, a2: 1, sign: '<=', rhs: 10, label: 'I' },
  { a1: 1, a2: 1, sign: '<=', rhs: 7, label: 'II' },
  { a1: 1, a2: 2, sign: '<=', rhs: 12, label: 'III' },
]);

const activePreset = computed(() => store.presets?.graphical[0] ?? null);

const presetConditionLatex = computed(() => {
  const p = activePreset.value?.payload;
  if (!p) return [];
  const fmt2 = (a1: number, a2: number) => {
    const t1 = a1 === 0 ? '' : a1 === 1 ? 'x_1' : a1 === -1 ? '-x_1' : `${a1}x_1`;
    if (a2 === 0) return t1 || '0';
    const abs2 = Math.abs(a2);
    const t2 = abs2 === 1 ? 'x_2' : `${abs2}x_2`;
    if (!t1) return a2 < 0 ? `-${t2}` : t2;
    return a2 < 0 ? `${t1} - ${t2}` : `${t1} + ${t2}`;
  };
  const lines = [`F(x_1, x_2) = ${fmt2(p.c1, p.c2)} \\to \\${p.sense}`];
  p.constraints.forEach((con) => {
    const signTex = con.sign === '<=' ? '\\le' : con.sign === '>=' ? '\\ge' : '=';
    lines.push(`${fmt2(con.a1, con.a2)} ${signTex} ${con.rhs}`);
  });
  return lines;
});

async function solveCurrent() {
  if (store.mode === 'preset' && activePreset.value) {
    await store.runGraphical(activePreset.value.payload);
    return;
  }
  const payload: GraphicalRequest = {
    sense: sense.value,
    c1: Number(c1.value),
    c2: Number(c2.value),
    constraints: constraints.value.map((con, idx) => ({
      a1: Number(con.a1),
      a2: Number(con.a2),
      sign: con.sign,
      rhs: Number(con.rhs),
      label: con.label || `(${idx + 1})`,
    })),
    non_negative_x1: nonNegX1.value,
    non_negative_x2: nonNegX2.value,
  };
  await store.runGraphical(payload);
}

function addConstraint() {
  if (constraints.value.length >= 12) return;
  constraints.value.push({
    a1: 1,
    a2: 1,
    sign: '<=',
    rhs: 6,
    label: `(${constraints.value.length + 1})`,
  });
}

function removeConstraint(idx: number) {
  if (constraints.value.length <= 1) return;
  constraints.value.splice(idx, 1);
}

watch(
  () => store.mode,
  () => {
    if (store.mode === 'preset' && activePreset.value) {
      void solveCurrent();
    }
  },
);

onMounted(async () => {
  await store.ensurePresets();
  if (store.mode === 'preset') {
    await solveCurrent();
  }
});
</script>

<template>
  <div class="space-y-6">
    <section class="rounded-lg border border-surface-border bg-surface-card p-5 space-y-4">
      <div class="grid grid-cols-1 md:grid-cols-[minmax(0,1fr)_auto] items-start gap-4">
        <div class="min-w-0">
          <h2 class="text-base font-semibold">
            {{ store.mode === 'preset' ? activePreset?.title ?? 'Графический метод' : 'Графический (геометрический) метод (свой ввод)' }}
          </h2>
          <p class="text-sm text-surface-muted mt-0.5 max-w-2xl">
            {{
              store.mode === 'preset'
                ? activePreset?.description
                : 'Задайте целевую функцию от x₁, x₂ и систему ограничений на плоскости.'
            }}
          </p>
        </div>
      </div>

      <!-- Preset math formulation -->
      <div
        v-if="store.mode === 'preset' && presetConditionLatex.length"
        class="rounded-md border border-surface-border bg-surface-subtle px-4 py-3 space-y-1 text-sm overflow-x-auto"
      >
        <div class="text-[11px] font-medium uppercase tracking-wider text-surface-muted mb-1">
          Математическая постановка
        </div>
        <div v-for="(line, idx) in presetConditionLatex" :key="idx">
          <KatexFormula :latex="line" />
        </div>
      </div>

      <form v-if="store.mode === 'custom'" class="space-y-4" @submit.prevent="solveCurrent">
        <div class="flex flex-wrap items-center gap-3">
          <span class="text-xs font-medium text-surface-muted">F(x₁, x₂) =</span>
          <input
            v-model.number="c1"
            type="number"
            step="any"
            required
            class="w-20 px-2 py-1 text-center font-mono text-sm rounded border border-surface-border bg-surface-canvas"
          />
          <span class="text-xs font-mono">x₁ +</span>
          <input
            v-model.number="c2"
            type="number"
            step="any"
            required
            class="w-20 px-2 py-1 text-center font-mono text-sm rounded border border-surface-border bg-surface-canvas"
          />
          <span class="text-xs font-mono">x₂ →</span>
          <select
            v-model="sense"
            class="px-2 py-1 text-sm font-mono rounded border border-surface-border bg-surface-subtle"
          >
            <option value="max">max</option>
            <option value="min">min</option>
          </select>

          <label class="inline-flex items-center gap-1.5 text-xs ml-2">
            <input v-model="nonNegX1" type="checkbox" />
            <span>x₁ ≥ 0</span>
          </label>
          <label class="inline-flex items-center gap-1.5 text-xs">
            <input v-model="nonNegX2" type="checkbox" />
            <span>x₂ ≥ 0</span>
          </label>
        </div>

        <div class="space-y-2">
          <div class="flex items-center justify-between">
            <span class="text-xs font-medium text-surface-muted">Ограничения:</span>
            <button
              type="button"
              class="inline-flex items-center gap-1 px-2.5 py-1.5 text-xs rounded border border-surface-border bg-surface-subtle hover:bg-surface-canvas"
              @click="addConstraint"
            >
              <Plus class="w-3.5 h-3.5" /> Ограничение
            </button>
          </div>

          <div
            v-for="(con, idx) in constraints"
            :key="idx"
            class="flex flex-wrap items-center gap-2 p-2.5 rounded border border-surface-border bg-surface-subtle"
          >
            <input
              v-model.number="con.a1"
              type="number"
              step="any"
              required
              class="w-20 px-2 py-1 text-center font-mono text-sm rounded border border-surface-border bg-surface-card"
            />
            <span class="text-xs font-mono">x₁ +</span>
            <input
              v-model.number="con.a2"
              type="number"
              step="any"
              required
              class="w-20 px-2 py-1 text-center font-mono text-sm rounded border border-surface-border bg-surface-card"
            />
            <span class="text-xs font-mono">x₂</span>
            <select
              v-model="con.sign"
              class="px-2 py-1 text-sm font-mono rounded border border-surface-border bg-surface-card"
            >
              <option value="<=">≤</option>
              <option value=">=">≥</option>
              <option value="=">=</option>
            </select>
            <input
              v-model.number="con.rhs"
              type="number"
              step="any"
              required
              class="w-20 px-2 py-1 text-center font-mono text-sm rounded border border-surface-border bg-surface-card"
            />
            <button
              v-if="constraints.length > 1"
              type="button"
              class="ml-auto text-surface-muted hover:text-red-500"
              @click="removeConstraint(idx)"
            >
              <Trash2 class="w-4 h-4" />
            </button>
          </div>
        </div>

        <div class="flex justify-end">
          <button
            type="submit"
            :disabled="store.loading"
            class="h-9 inline-flex items-center gap-2 px-4 text-sm font-medium rounded-md text-white bg-surface-accent hover:opacity-90 disabled:opacity-50"
          >
            <Play class="w-4 h-4" />
            <span>Построить и решить</span>
          </button>
        </div>
      </form>
    </section>

    <GraphicalSteps v-if="store.graphicalSolution" :solution="store.graphicalSolution" />
  </div>
</template>
