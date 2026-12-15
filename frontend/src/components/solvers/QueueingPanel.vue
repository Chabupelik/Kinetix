<script setup lang="ts">
import { computed, onMounted, ref, watch } from 'vue';
import { Play } from 'lucide-vue-next';
import { useSolverStore } from '@/stores/solver';
import QueueingSteps from '@/components/solvers/QueueingSteps.vue';
import type { QueueingRequest } from '@/types/solver';

const store = useSolverStore();

const selectedPresetId = ref('variant_1_azs');
const channels = ref(4);
const arrivalRate = ref(3);
const serviceTime = ref(1);
const queueMode = ref<'zero' | 'finite' | 'infinite'>('zero');
const queueLimit = ref(3);

const presets = computed(() => store.presets?.queueing ?? []);
const activePreset = computed(
  () => presets.value.find((p) => p.id === selectedPresetId.value) ?? presets.value[0] ?? null,
);

async function solveCurrent() {
  if (store.mode === 'preset' && activePreset.value) {
    await store.runQueueing(activePreset.value.payload);
    return;
  }
  const payload: QueueingRequest = {
    channels: Number(channels.value),
    arrival_rate: Number(arrivalRate.value),
    service_time: Number(serviceTime.value),
    queue_limit:
      queueMode.value === 'zero'
        ? 0
        : queueMode.value === 'infinite'
          ? null
          : Number(queueLimit.value),
  };
  await store.runQueueing(payload);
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
            {{ store.mode === 'preset' ? activePreset?.title ?? 'Система массового обслуживания' : 'Расчёт СМО (свой ввод)' }}
          </h2>
          <p class="text-sm text-surface-muted mt-0.5 max-w-2xl">
            {{
              store.mode === 'preset'
                ? activePreset?.description
                : 'Модели Эрланга M/M/n/0 (с отказами), M/M/n/m (с ограниченной очередью) и M/M/n/∞.'
            }}
          </p>
        </div>

        <div v-if="store.mode === 'preset' && presets.length > 1" class="shrink-0 flex items-center gap-2 md:justify-end">
          <label for="q-preset-select" class="text-xs text-surface-muted whitespace-nowrap">
            Вариант:
          </label>
          <select
            id="q-preset-select"
            v-model="selectedPresetId"
            class="h-9 w-64 sm:w-72 px-2.5 text-xs rounded-md border border-surface-border bg-surface-subtle text-surface-text"
          >
            <option v-for="p in presets" :key="p.id" :value="p.id">
              {{ p.title }}
            </option>
          </select>
        </div>
      </div>

      <form v-if="store.mode === 'custom'" class="space-y-4" @submit.prevent="solveCurrent">
        <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          <label class="block space-y-1">
            <span class="text-xs font-medium text-surface-muted">Число каналов (n)</span>
            <input
              v-model.number="channels"
              type="number"
              min="1"
              max="50"
              required
              class="w-full px-3 py-2 font-mono text-sm rounded border border-surface-border bg-surface-canvas"
            />
          </label>
          <label class="block space-y-1">
            <span class="text-xs font-medium text-surface-muted">Интенсивность потока (λ)</span>
            <input
              v-model.number="arrivalRate"
              type="number"
              step="any"
              min="0.0001"
              required
              class="w-full px-3 py-2 font-mono text-sm rounded border border-surface-border bg-surface-canvas"
            />
          </label>
          <label class="block space-y-1">
            <span class="text-xs font-medium text-surface-muted">Время обслуживания (Tобс)</span>
            <input
              v-model.number="serviceTime"
              type="number"
              step="any"
              min="0.0001"
              required
              class="w-full px-3 py-2 font-mono text-sm rounded border border-surface-border bg-surface-canvas"
            />
          </label>
          <div class="space-y-1">
            <span class="text-xs font-medium text-surface-muted">Тип очереди</span>
            <div class="flex gap-2">
              <select
                v-model="queueMode"
                class="w-full px-3 py-2 text-sm rounded border border-surface-border bg-surface-canvas"
              >
                <option value="zero">С отказами (m = 0)</option>
                <option value="finite">Ограниченная (m)</option>
                <option value="infinite">Неограниченная (∞)</option>
              </select>
              <input
                v-if="queueMode === 'finite'"
                v-model.number="queueLimit"
                type="number"
                min="1"
                max="50"
                required
                aria-label="Мест в очереди m"
                class="w-20 px-2 py-2 font-mono text-sm rounded border border-surface-border bg-surface-canvas"
              />
            </div>
          </div>
        </div>

        <div class="flex justify-end">
          <button
            type="submit"
            :disabled="store.loading"
            class="h-9 inline-flex items-center gap-2 px-4 text-sm font-medium rounded-md text-white bg-surface-accent hover:opacity-90 disabled:opacity-50"
          >
            <Play class="w-4 h-4" />
            <span>Рассчитать СМО</span>
          </button>
        </div>
      </form>
    </section>

    <QueueingSteps v-if="store.queueingSolution" :solution="store.queueingSolution" />
  </div>
</template>
