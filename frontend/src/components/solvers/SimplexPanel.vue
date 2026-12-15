<script setup lang="ts">
import { computed, onMounted, ref, watch } from 'vue';
import { Play, Plus, Trash2 } from 'lucide-vue-next';
import { useSolverStore } from '@/stores/solver';
import KatexFormula from '@/components/common/KatexFormula.vue';
import SimplexSteps from '@/components/solvers/SimplexSteps.vue';
import type { LinearConstraint, SimplexRequest } from '@/types/solver';

const store = useSolverStore();

const selectedPresetId = ref('variant_6_lp');
const sense = ref<'max' | 'min'>('max');
const objective = ref<number[]>([6, 5, 4]);
const constraints = ref<LinearConstraint[]>([
  { coeffs: [2, 1, 1], sign: '<=', rhs: 180 },
  { coeffs: [1, 3, 2], sign: '<=', rhs: 300 },
  { coeffs: [2, 1, 2], sign: '<=', rhs: 240 },
]);

const presets = computed(() => store.presets?.simplex ?? []);
const activePreset = computed(
  () => presets.value.find((p) => p.id === selectedPresetId.value) ?? presets.value[0] ?? null,
);

const presetConditionLatex = computed(() => {
  const p = activePreset.value?.payload;
  if (!p) return [];
  const names = p.variable_names ?? p.objective.map((_, i) => `x_{${i + 1}}`);
  const fmtLin = (coeffs: number[]) => {
    const terms: string[] = [];
    coeffs.forEach((c, idx) => {
      if (c === 0) return;
      const absC = Math.abs(c);
      const coef = absC === 1 ? '' : String(absC);
      const term = `${coef}${names[idx]}`;
      if (!terms.length) terms.push(c < 0 ? `-${term}` : term);
      else terms.push(c < 0 ? ` - ${term}` : ` + ${term}`);
    });
    return terms.length ? terms.join('') : '0';
  };
  const lines = [`F = ${fmtLin(p.objective)} \\to \\${p.sense}`];
  p.constraints.forEach((con) => {
    const signTex = con.sign === '<=' ? '\\le' : con.sign === '>=' ? '\\ge' : '=';
    lines.push(`${fmtLin(con.coeffs)} ${signTex} ${con.rhs}`);
  });
  return lines;
});

async function solveCurrent() {
  if (store.mode === 'preset' && activePreset.value) {
    await store.runSimplex(activePreset.value.payload);
    return;
  }
  const payload: SimplexRequest = {
    sense: sense.value,
    objective: objective.value.map(Number),
    constraints: constraints.value.map((c) => ({
      coeffs: c.coeffs.map(Number),
      sign: c.sign,
      rhs: Number(c.rhs),
    })),
  };
  await store.runSimplex(payload);
}

function addVariable() {
  if (objective.value.length >= 12) return;
  objective.value.push(1);
  for (const con of constraints.value) {
    con.coeffs.push(0);
  }
}

function removeVariable(idx: number) {
  if (objective.value.length <= 2) return;
  objective.value.splice(idx, 1);
  for (const con of constraints.value) {
    con.coeffs.splice(idx, 1);
  }
}

function addConstraint() {
  if (constraints.value.length >= 15) return;
  constraints.value.push({
    coeffs: new Array(objective.value.length).fill(1),
    sign: '<=',
    rhs: 10,
  });
}

function removeConstraint(idx: number) {
  if (constraints.value.length <= 1) return;
  constraints.value.splice(idx, 1);
}

watch(
  () => [store.mode, selectedPresetId.value],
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
            {{ store.mode === 'preset' ? activePreset?.title ?? 'Симплекс-метод' : 'Симплекс-метод (свой ввод)' }}
          </h2>
          <p class="text-sm text-surface-muted mt-0.5 max-w-2xl">
            {{
              store.mode === 'preset'
                ? activePreset?.description
                : 'Задайте целевую функцию и линейные ограничения (поддерживаются ≤, ≥ и =).'
            }}
          </p>
        </div>

        <div v-if="store.mode === 'preset' && presets.length > 1" class="shrink-0 flex items-center gap-2 md:justify-end">
          <label for="sx-preset-select" class="text-xs text-surface-muted whitespace-nowrap">
            Задача:
          </label>
          <select
            id="sx-preset-select"
            v-model="selectedPresetId"
            class="h-9 w-64 sm:w-72 px-2.5 text-xs rounded-md border border-surface-border bg-surface-subtle text-surface-text"
          >
            <option v-for="p in presets" :key="p.id" :value="p.id">
              {{ p.title }}
            </option>
          </select>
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

      <!-- Custom LP builder -->
      <form v-if="store.mode === 'custom'" class="space-y-4" @submit.prevent="solveCurrent">
        <div class="flex flex-wrap items-center gap-2">
          <button
            type="button"
            class="inline-flex items-center gap-1 px-2.5 py-1.5 text-xs rounded border border-surface-border bg-surface-subtle hover:bg-surface-canvas"
            @click="addVariable"
          >
            <Plus class="w-3.5 h-3.5" /> Переменная
          </button>
          <button
            type="button"
            class="inline-flex items-center gap-1 px-2.5 py-1.5 text-xs rounded border border-surface-border bg-surface-subtle hover:bg-surface-canvas"
            @click="addConstraint"
          >
            <Plus class="w-3.5 h-3.5" /> Ограничение
          </button>
        </div>

        <div class="space-y-2">
          <div class="text-xs font-medium text-surface-muted">Целевая функция F(x):</div>
          <div class="flex flex-wrap items-center gap-2">
            <div
              v-for="(_, j) in objective"
              :key="`obj-${j}`"
              class="inline-flex items-center gap-1"
            >
              <input
                v-model.number="objective[j]"
                type="number"
                step="any"
                required
                class="w-16 px-2 py-1 text-center font-mono text-sm rounded border border-surface-border bg-surface-canvas"
              />
              <span class="text-xs font-mono">x{{ j + 1 }}</span>
              <button
                v-if="objective.length > 2"
                type="button"
                class="text-surface-muted hover:text-red-500"
                @click="removeVariable(j)"
              >
                <Trash2 class="w-3 h-3" />
              </button>
            </div>
            <span class="text-xs text-surface-muted">→</span>
            <select
              v-model="sense"
              class="px-2 py-1 text-sm font-mono rounded border border-surface-border bg-surface-subtle"
            >
              <option value="max">max</option>
              <option value="min">min</option>
            </select>
          </div>
        </div>

        <div class="space-y-2">
          <div class="text-xs font-medium text-surface-muted">Ограничения (xⱼ ≥ 0):</div>
          <div
            v-for="(con, i) in constraints"
            :key="`con-${i}`"
            class="flex flex-wrap items-center gap-2 p-2.5 rounded border border-surface-border bg-surface-subtle"
          >
            <div v-for="(_, j) in objective" :key="`c-${i}-${j}`" class="inline-flex items-center gap-1">
              <input
                v-model.number="con.coeffs[j]"
                type="number"
                step="any"
                required
                class="w-16 px-2 py-1 text-center font-mono text-sm rounded border border-surface-border bg-surface-card"
              />
              <span class="text-xs font-mono text-surface-muted">x{{ j + 1 }}</span>
            </div>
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
              @click="removeConstraint(i)"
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
            <span>Решить симплекс-методом</span>
          </button>
        </div>
      </form>
    </section>

    <SimplexSteps v-if="store.simplexSolution" :solution="store.simplexSolution" />
  </div>
</template>
