import type {
  GraphicalRequest,
  GraphicalSolution,
  PresetsBundle,
  QueueingRequest,
  QueueingSolution,
  ResponseError,
  ResponseOK,
  SimplexRequest,
  SimplexSolution,
  TransportationRequest,
  TransportationSolution,
} from '@/types/solver';

async function requestJson<T>(url: string, options?: RequestInit): Promise<T> {
  const response = await fetch(url, {
    headers: {
      'Content-Type': 'application/json',
    },
    ...options,
  });

  const payload = (await response.json()) as ResponseOK<T> | ResponseError;
  if (!response.ok || payload.status === 'error') {
    const err = payload as ResponseError;
    const details = err.details?.length ? ` (${err.details.join('; ')})` : '';
    throw new Error(`${err.message || 'Ошибка запроса к API'}${details}`);
  }
  return payload.data;
}

export const solverApi = {
  getPresets: (): Promise<PresetsBundle> => requestJson<PresetsBundle>('/api/presets'),

  solveTransportation: (payload: TransportationRequest): Promise<TransportationSolution> =>
    requestJson<TransportationSolution>('/api/solve/transportation', {
      method: 'POST',
      body: JSON.stringify(payload),
    }),

  solveTransportationViaSimplex: (payload: TransportationRequest): Promise<SimplexSolution> =>
    requestJson<SimplexSolution>('/api/solve/transportation-as-simplex', {
      method: 'POST',
      body: JSON.stringify(payload),
    }),

  solveSimplex: (payload: SimplexRequest): Promise<SimplexSolution> =>
    requestJson<SimplexSolution>('/api/solve/simplex', {
      method: 'POST',
      body: JSON.stringify(payload),
    }),

  solveGraphical: (payload: GraphicalRequest): Promise<GraphicalSolution> =>
    requestJson<GraphicalSolution>('/api/solve/graphical', {
      method: 'POST',
      body: JSON.stringify(payload),
    }),

  solveQueueing: (payload: QueueingRequest): Promise<QueueingSolution> =>
    requestJson<QueueingSolution>('/api/solve/queueing', {
      method: 'POST',
      body: JSON.stringify(payload),
    }),
};
