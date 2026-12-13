import { defineStore } from 'pinia';
import { ref } from 'vue';
import { solverApi } from '@/api/client';
import type {
  AppMode,
  GraphicalRequest,
  GraphicalSolution,
  MethodKey,
  PresetsBundle,
  QueueingRequest,
  QueueingSolution,
  SimplexRequest,
  SimplexSolution,
  TransportationRequest,
  TransportationSolution,
} from '@/types/solver';

export const useSolverStore = defineStore('solver', () => {
  const activeMethod = ref<MethodKey>('transportation');
  const mode = ref<AppMode>('preset');
  const presets = ref<PresetsBundle | null>(null);
  const presetsLoading = ref(false);

  const loading = ref(false);
  const errorMessage = ref<string | null>(null);

  const transportationSolution = ref<TransportationSolution | null>(null);
  const transportationSimplexCheck = ref<SimplexSolution | null>(null);
  const simplexSolution = ref<SimplexSolution | null>(null);
  const graphicalSolution = ref<GraphicalSolution | null>(null);
  const queueingSolution = ref<QueueingSolution | null>(null);

  async function ensurePresets(): Promise<PresetsBundle> {
    if (presets.value) return presets.value;
    presetsLoading.value = true;
    errorMessage.value = null;
    try {
      presets.value = await solverApi.getPresets();
      return presets.value;
    } catch (err) {
      errorMessage.value = err instanceof Error ? err.message : 'Не удалось загрузить варианты';
      throw err;
    } finally {
      presetsLoading.value = false;
    }
  }

  async function runTransportation(payload: TransportationRequest): Promise<void> {
    loading.value = true;
    errorMessage.value = null;
    transportationSimplexCheck.value = null;
    try {
      transportationSolution.value = await solverApi.solveTransportation(payload);
    } catch (err) {
      errorMessage.value = err instanceof Error ? err.message : 'Ошибка расчёта транспортной задачи';
    } finally {
      loading.value = false;
    }
  }

  async function runTransportationViaSimplex(payload: TransportationRequest): Promise<void> {
    loading.value = true;
    errorMessage.value = null;
    try {
      transportationSimplexCheck.value = await solverApi.solveTransportationViaSimplex(payload);
    } catch (err) {
      errorMessage.value = err instanceof Error ? err.message : 'Ошибка проверки симплекс-методом';
    } finally {
      loading.value = false;
    }
  }

  async function runSimplex(payload: SimplexRequest): Promise<void> {
    loading.value = true;
    errorMessage.value = null;
    try {
      simplexSolution.value = await solverApi.solveSimplex(payload);
    } catch (err) {
      errorMessage.value = err instanceof Error ? err.message : 'Ошибка расчёта симплекс-методом';
    } finally {
      loading.value = false;
    }
  }

  async function runGraphical(payload: GraphicalRequest): Promise<void> {
    loading.value = true;
    errorMessage.value = null;
    try {
      graphicalSolution.value = await solverApi.solveGraphical(payload);
    } catch (err) {
      errorMessage.value = err instanceof Error ? err.message : 'Ошибка графического расчёта';
    } finally {
      loading.value = false;
    }
  }

  async function runQueueing(payload: QueueingRequest): Promise<void> {
    loading.value = true;
    errorMessage.value = null;
    try {
      queueingSolution.value = await solverApi.solveQueueing(payload);
    } catch (err) {
      errorMessage.value = err instanceof Error ? err.message : 'Ошибка расчёта СМО';
    } finally {
      loading.value = false;
    }
  }

  return {
    activeMethod,
    mode,
    presets,
    presetsLoading,
    loading,
    errorMessage,
    transportationSolution,
    transportationSimplexCheck,
    simplexSolution,
    graphicalSolution,
    queueingSolution,
    ensurePresets,
    runTransportation,
    runTransportationViaSimplex,
    runSimplex,
    runGraphical,
    runQueueing,
  };
});
