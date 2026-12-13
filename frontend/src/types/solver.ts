export type MethodKey = 'transportation' | 'simplex' | 'graphical' | 'queueing';
export type AppMode = 'preset' | 'custom';

export interface FormattedNumber {
  exact: string;
  value: number;
  latex: string;
}

export interface ResponseOK<T> {
  status: 'ok';
  data: T;
}

export interface ResponseError {
  status: 'error';
  message: string;
  details?: string[] | null;
}

export interface TransportationRequest {
  supplies: number[];
  demands: number[];
  costs: number[][];
  initial_method: 'least_cost' | 'northwest';
  supplier_labels?: string[] | null;
  consumer_labels?: string[] | null;
}

export interface TransportationCellInfo {
  row: number;
  col: number;
  cost: FormattedNumber;
  allocation: FormattedNumber | null;
  is_basic: boolean;
  is_degenerate_zero: boolean;
  delta: FormattedNumber | null;
  cycle_sign: '+' | '-' | null;
  is_entering: boolean;
  is_leaving: boolean;
}

export interface TransportationIteration {
  step_index: number;
  title: string;
  description: string;
  total_cost: FormattedNumber;
  u_potentials: (FormattedNumber | null)[];
  v_potentials: (FormattedNumber | null)[];
  equations_latex: string[];
  cells: TransportationCellInfo[][];
  entering_cell: [number, number] | null;
  leaving_cell: [number, number] | null;
  theta: FormattedNumber | null;
  cycle: [number, number, '+' | '-'][];
  is_optimal: boolean;
  degeneracy_resolved: boolean;
  degeneracy_note: string | null;
}

export interface TransportationSolution {
  is_balanced: boolean;
  balance_note: string;
  initial_method: 'least_cost' | 'northwest';
  supplier_labels: string[];
  consumer_labels: string[];
  balanced_supplies: FormattedNumber[];
  balanced_demands: FormattedNumber[];
  initial_allocation_log: string[];
  iterations: TransportationIteration[];
  optimal_cost: FormattedNumber;
  optimal_plan: FormattedNumber[][];
  has_alternative_optima: boolean;
  summary_latex: string;
  notes: string[];
}

export interface LinearConstraint {
  coeffs: number[];
  sign: '<=' | '>=' | '=';
  rhs: number;
}

export interface SimplexRequest {
  sense: 'max' | 'min';
  objective: number[];
  constraints: LinearConstraint[];
  variable_names?: string[] | null;
}

export interface SimplexTableau {
  iteration: number;
  phase: number;
  title: string;
  var_names: string[];
  basis_indices: number[];
  basis_names: string[];
  c_b: FormattedNumber[];
  c_j: FormattedNumber[];
  rows: FormattedNumber[][];
  rhs: FormattedNumber[];
  deltas: FormattedNumber[];
  ratios: (FormattedNumber | null)[];
  objective_value: FormattedNumber;
  pivot_row: number | null;
  pivot_col: number | null;
  pivot_element: FormattedNumber | null;
  explanation: string;
}

export interface SimplexSolution {
  status: 'optimal' | 'unbounded' | 'infeasible';
  sense: 'max' | 'min';
  original_var_names: string[];
  canonical_description: string[];
  canonical_latex: string[];
  tableaux: SimplexTableau[];
  solution_vector: FormattedNumber[] | null;
  optimal_value: FormattedNumber | null;
  summary: string;
  summary_latex: string;
}

export interface GraphicalConstraint {
  a1: number;
  a2: number;
  sign: '<=' | '>=' | '=';
  rhs: number;
  label?: string | null;
}

export interface GraphicalRequest {
  sense: 'max' | 'min';
  c1: number;
  c2: number;
  constraints: GraphicalConstraint[];
  non_negative_x1: boolean;
  non_negative_x2: boolean;
}

export interface GraphicalLineInfo {
  index: number;
  label: string;
  equation_latex: string;
  intercepts_text: string;
  segment: [[number, number], [number, number]] | null;
}

export interface GraphicalVertex {
  label: string;
  x1: FormattedNumber;
  x2: FormattedNumber;
  objective_value: FormattedNumber;
  is_optimal: boolean;
}

export interface GraphicalStep {
  title: string;
  description: string;
  latex: string[];
}

export interface GraphicalPlotData {
  x_min: number;
  x_max: number;
  y_min: number;
  y_max: number;
  lines: GraphicalLineInfo[];
  feasible_polygon: [number, number][];
  vertices: GraphicalVertex[];
  gradient_vector: [number, number];
  optimal_level_line: [[number, number], [number, number]] | null;
  optimal_edge: [[number, number], [number, number]] | null;
}

export interface GraphicalSolution {
  status: 'optimal' | 'unbounded' | 'infeasible';
  sense: 'max' | 'min';
  is_bounded_region: boolean;
  multiple_optima: boolean;
  objective_latex: string;
  steps: GraphicalStep[];
  plot: GraphicalPlotData;
  optimal_point: [FormattedNumber, FormattedNumber] | null;
  optimal_value: FormattedNumber | null;
  summary: string;
  summary_latex: string;
}

export interface QueueingRequest {
  channels: number;
  arrival_rate: number;
  service_time?: number | null;
  service_rate?: number | null;
  queue_limit?: number | null;
}

export interface QueueingStep {
  title: string;
  description: string;
  formula_latex: string;
  result_text: string;
}

export interface QueueingStateProbability {
  state: number;
  label: string;
  probability: FormattedNumber;
  percent: number;
}

export interface QueueingControlAnswer {
  number: number;
  question: string;
  symbol: string;
  value: FormattedNumber;
  explanation: string;
}

export interface QueueingSolution {
  model_type: 'M/M/n/0' | 'M/M/n/m' | 'M/M/n/inf';
  model_title: string;
  channels: number;
  queue_limit: number | null;
  arrival_rate: FormattedNumber;
  service_time: FormattedNumber;
  service_rate: FormattedNumber;
  load_factor: FormattedNumber;
  channel_load: FormattedNumber;
  idle_probability: FormattedNumber;
  refusal_probability: FormattedNumber;
  relative_throughput: FormattedNumber;
  absolute_throughput: FormattedNumber;
  avg_busy_channels: FormattedNumber;
  channel_utilization: FormattedNumber;
  queue_probability: FormattedNumber | null;
  avg_queue_length: FormattedNumber | null;
  avg_queue_time: FormattedNumber | null;
  avg_system_length: FormattedNumber | null;
  avg_system_time: FormattedNumber | null;
  state_probabilities: QueueingStateProbability[];
  steps: QueueingStep[];
  control_questions: QueueingControlAnswer[];
  summary_latex: string;
}

export interface NamedPreset<T> {
  id: string;
  title: string;
  subtitle: string;
  description: string;
  payload: T;
}

export interface PresetsBundle {
  transportation: NamedPreset<TransportationRequest>[];
  simplex: NamedPreset<SimplexRequest>[];
  graphical: NamedPreset<GraphicalRequest>[];
  queueing: NamedPreset<QueueingRequest>[];
}
