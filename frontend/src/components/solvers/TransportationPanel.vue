<script setup lang="ts">
import { computed, onMounted, ref, watch } from 'vue';
import { CheckCircle2, Play, Plus, Trash2 } from 'lucide-vue-next';
import { useSolverStore } from '@/stores/solver';
import TransportationSteps from '@/components/solvers/TransportationSteps.vue';
import type { TransportationRequest } from '@/types/solver';

const store = useSolverStore();

const initialMethod = ref<'least_cost' | 'northwest'>('least_cost');
const supplies = ref<number[]>([60, 20, 20]);
const demands = ref<number[]>([20, 10, 30, 40]);
const costs = ref<number[][]>([
  [5, 8, 7, 4],
  [6, 6, 5, 2],
  [3, 4, 8, 3],
]);

const activePreset = computed(() => store.presets?.transportation[0] ?? null);

const currentPayload = computed<TransportationRequest>(() => {
  if (store.mode === 'preset' && activePreset.value) {
    return {
      ...activePreset.value.payload,
      initial_method: initialMethod.value,
    };
  }
  return {
    supplies: supplies.value.map(Number),
    demands: demands.value.map(Number),
    costs: costs.value.map((row) => row.map(Number)),
    initial_method: initialMethod.value,
  };
});

async function solveCurrent() {
  await store.runTransportation(currentPayload.value);
}

async function checkViaSimplex() {
  await store.runTransportationViaSimplex(currentPayload.value);
}

function addSupplier() {
  if (supplies.value.length >= 10) return;
  supplies.value.push(10);
  costs.value.push(new Array(demands.value.length).fill(1));
}

function removeSupplier(idx: number) {
  if (supplies.value.length <= 2) return;
  supplies.value.splice(idx, 1);
  costs.value.splice(idx, 1);
}

function addConsumer() {
  if (demands.value.length >= 10) return;
  demands.value.push(10);
  for (const row of costs.value) {
    row.push(1);
  }
}

function removeConsumer(idx: number) {
  if (demands.value.length <= 2) return;
  demands.value.splice(idx, 1);
  for (const row of costs.value) {
    row.splice(idx, 1);
  }
}

watch(
  () => [store.mode, initialMethod.value],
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
    <!-- Controls card -->
    <section class="rounded-lg border border-surface-border bg-surface-card p-5 space-y-4">
      <div class="grid grid-cols-1 md:grid-cols-[minmax(0,1fr)_auto] items-start gap-4">
        <div class="min-w-0">
          <h2 class="text-base font-semibold">
            {{ store.mode === 'preset' ? activePreset?.title ?? 'Вариант №6' : 'Транспортная задача (свой ввод)' }}
          </h2>
          <p class="text-sm text-surface-muted mt-0.5 max-w-2xl">
            {{
              store.mode === 'preset'
                ? activePreset?.description
                : 'Задайте запасы поставщиков, потребности потребителей и матрицу тарифов.'
            }}
          </p>
        </div>

        <div class="shrink-0 flex flex-wrap items-center gap-2 md:justify-end">
          <label for="tr-init-method" class="text-xs text-surface-muted whitespace-nowrap">
            Опорный план:
          </label>
          <select
            id="tr-init-method"
            v-model="initialMethod"
            class="h-9 w-64 px-2.5 text-xs rounded-md border border-surface-border bg-surface-subtle text-surface-text"
          >
            <option value="least_cost">Метод минимального элемента</option>
            <option value="northwest">Метод северо-западного угла</option>
          </select>

          <button
            type="button"
            class="h-9 inline-flex items-center gap-1.5 px-3 text-xs font-medium rounded-md border border-surface-border bg-surface-subtle hover:bg-surface-canvas whitespace-nowrap transition-colors"
            :disabled="store.loading"
            @click="checkViaSimplex"
          >
            <CheckCircle2 class="w-3.5 h-3.5 shrink-0" />
            <span>Проверить симплексом</span>
          </button>
        </div>
      </div>

      <!-- Preset condition matrix -->
      <div
        v-if="store.mode === 'preset' && activePreset"
        class="table-wrapper"
        tabindex="0"
        role="region"
        aria-label="Условие Варианта №6"
      >
        <table class="w-full border-collapse text-sm tabular-nums">
          <thead>
            <tr class="bg-surface-tableHead border-b border-surface-border">
              <th scope="col" class="px-3 py-2 text-left font-medium text-surface-muted border-r border-surface-border">
                Поставщики \ Потреб.
              </th>
              <th
                v-for="(_, j) in activePreset.payload.demands"
                :key="j"
                scope="col"
                class="px-3 py-2 text-center font-medium border-r border-surface-border"
              >
                B{{ j + 1 }}
              </th>
              <th scope="col" class="px-3 py-2 text-center font-medium text-surface-muted">Запасы aᵢ</th>
            </tr>
          </thead>
          <tbody>
            <tr
              v-for="(row, i) in activePreset.payload.costs"
              :key="i"
              class="border-b border-surface-border"
              :class="i % 2 === 1 ? 'bg-surface-rowAlt' : ''"
            >
              <th scope="row" class="px-3 py-2 text-left font-medium bg-surface-subtle border-r border-surface-border">
                A{{ i + 1 }}
              </th>
              <td
                v-for="(val, j) in row"
                :key="j"
                class="px-3 py-2 text-center font-mono border-r border-surface-border"
              >
                {{ val }}
              </td>
              <td class="px-3 py-2 text-center font-mono font-semibold bg-surface-subtle">
                {{ activePreset.payload.supplies[i] }}
              </td>
            </tr>
            <tr class="bg-surface-tableHead">
              <th scope="row" class="px-3 py-2 text-left font-medium text-surface-muted border-r border-surface-border">
                Потребности bⱼ
              </th>
              <td
                v-for="(dem, j) in activePreset.payload.demands"
                :key="j"
                class="px-3 py-2 text-center font-mono font-semibold border-r border-surface-border"
              >
                {{ dem }}
              </td>
              <td class="px-3 py-2 text-center font-mono font-semibold">100</td>
            </tr>
          </tbody>
        </table>
      </div>

      <!-- Custom editor -->
      <form v-else class="space-y-4" @submit.prevent="solveCurrent">
        <div class="flex flex-wrap gap-2">
          <button
            type="button"
            class="inline-flex items-center gap-1 px-2.5 py-1.5 text-xs rounded border border-surface-border bg-surface-subtle hover:bg-surface-canvas"
            @click="addSupplier"
          >
            <Plus class="w-3.5 h-3.5" /> Поставщик
          </button>
          <button
            type="button"
            class="inline-flex items-center gap-1 px-2.5 py-1.5 text-xs rounded border border-surface-border bg-surface-subtle hover:bg-surface-canvas"
            @click="addConsumer"
          >
            <Plus class="w-3.5 h-3.5" /> Потребитель
          </button>
        </div>

        <div class="table-wrapper" tabindex="0" role="region" aria-label="Редактор матрицы транспортной задачи">
          <table class="w-full border-collapse text-sm tabular-nums">
            <thead>
              <tr class="bg-surface-tableHead border-b border-surface-border">
                <th scope="col" class="px-3 py-2 text-left font-medium text-surface-muted border-r border-surface-border">
                  A \ B
                </th>
                <th
                  v-for="(_, j) in demands"
                  :key="j"
                  scope="col"
                  class="px-2 py-2 text-center font-medium border-r border-surface-border"
                >
                  <div class="inline-flex items-center gap-1">
                    <span>B{{ j + 1 }}</span>
                    <button
                      v-if="demands.length > 2"
                      type="button"
                      class="text-surface-muted hover:text-red-500"
                      :aria-label="`Удалить потребителя B${j + 1}`"
                      @click="removeConsumer(j)"
                    >
                      <Trash2 class="w-3 h-3" />
                    </button>
                  </div>
                </th>
                <th scope="col" class="px-3 py-2 text-center font-medium text-surface-muted">Запасы aᵢ</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="(row, i) in costs" :key="i" class="border-b border-surface-border">
                <th scope="row" class="px-2 py-2 text-left font-medium bg-surface-subtle border-r border-surface-border">
                  <div class="inline-flex items-center gap-1">
                    <span>A{{ i + 1 }}</span>
                    <button
                      v-if="supplies.length > 2"
                      type="button"
                      class="text-surface-muted hover:text-red-500"
                      :aria-label="`Удалить поставщика A${i + 1}`"
                      @click="removeSupplier(i)"
                    >
                      <Trash2 class="w-3 h-3" />
                    </button>
                  </div>
                </th>
                <td v-for="(_, j) in row" :key="j" class="p-1.5 border-r border-surface-border">
                  <input
                    v-model.number="costs[i][j]"
                    type="number"
                    step="any"
                    min="0"
                    required
                    :aria-label="`Тариф c_${i + 1}_${j + 1}`"
                    class="w-16 px-2 py-1 text-center font-mono text-sm rounded border border-surface-border bg-surface-canvas"
                  />
                </td>
                <td class="p-1.5 bg-surface-subtle">
                  <input
                    v-model.number="supplies[i]"
                    type="number"
                    step="any"
                    min="0.001"
                    required
                    :aria-label="`Запас A${i + 1}`"
                    class="w-20 px-2 py-1 text-center font-mono text-sm rounded border border-surface-border bg-surface-card"
                  />
                </td>
              </tr>
              <tr class="bg-surface-tableHead">
                <th scope="row" class="px-3 py-2 text-left font-medium text-surface-muted border-r border-surface-border">
                  Потреб. bⱼ
                </th>
                <td v-for="(_, j) in demands" :key="j" class="p-1.5 border-r border-surface-border">
                  <input
                    v-model.number="demands[j]"
                    type="number"
                    step="any"
                    min="0.001"
                    required
                    :aria-label="`Потребность B${j + 1}`"
                    class="w-16 px-2 py-1 text-center font-mono text-sm rounded border border-surface-border bg-surface-card"
                  />
                </td>
                <td class="px-2 py-2 text-center text-xs font-mono text-surface-muted">
                  Σa={{ supplies.reduce((a, b) => a + (Number(b) || 0), 0) }} / Σb={{ demands.reduce((a, b) => a + (Number(b) || 0), 0) }}
                </td>
              </tr>
            </tbody>
          </table>
        </div>

        <div class="flex justify-end">
          <button
            type="submit"
            :disabled="store.loading"
            class="h-9 inline-flex items-center gap-2 px-4 text-sm font-medium rounded-md text-white bg-surface-accent hover:opacity-90 disabled:opacity-50"
          >
            <Play class="w-4 h-4" />
            <span>Решить методом потенциалов</span>
          </button>
        </div>
      </form>
    </section>

    <TransportationSteps
      v-if="store.transportationSolution"
      :solution="store.transportationSolution"
      :simplex-check="store.transportationSimplexCheck"
    />
  </div>
</template>
