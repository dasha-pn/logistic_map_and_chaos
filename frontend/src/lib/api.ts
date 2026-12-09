/** Shared typed contract. Set VITE_API_URL for a separately deployed FastAPI service. */
const base = (import.meta.env.VITE_API_URL ?? '').replace(/\/$/, '');

export type Pt = { x: number; y: number };
export type Segment = {
  iteration: number;
  kind: 'vertical' | 'horizontal';
  x1: number;
  y1: number;
  x2: number;
  y2: number;
};
export type CobwebResult = {
  r: number;
  x0: number;
  steps: number;
  curve: Pt[];
  diagonal: Pt[];
  trajectory: number[];
  segments: Segment[];
};
export type BifurcationResult = {
  r_min: number;
  r_max: number;
  total_points: number;
  r_values: number[];
  x_values: number[];
  interpretation: string;
};
export type FixedPoint = {
  x: number;
  multiplier: number;
  classification: string;
  note: string | null;
};
export type Cycle2 = {
  exists: boolean;
  points: number[];
  multiplier: number | null;
  classification: string;
};
export type ValidationSummary = {
  thresholds: {
    period_losing_stability: number;
    r: number;
    method: string;
    residual: number;
  }[];
  regimes: {
    r: number;
    predicted_period: number;
    observed_period: number | null;
    matched: boolean;
    multiplier: number | null;
    max_return_difference: number | null;
    status: string;
  }[];
  all_regimes_match: boolean;
  transient: number;
  tolerance: number;
  interpretation: string;
};
export type Detection = { period: number | null; [key: string]: unknown };
export type PrecisionResult = {
  first_threshold_crossing: number | null;
  samples: {
    step: number;
    float32: number;
    float64: number;
    absolute_difference: number;
  }[];
};
export type TransientResult = {
  period: number;
  measurements: {
    transient: number;
    max_return_error: number;
    mean_return_error: number;
  }[];
};

export type EulerMappingResult = {
  h: number;
  a: number;
  ha: number;
  r_eff: number;
  scale_y_to_x: number;
  scale_x_to_y: number;
  x0_eff: number | null;
  canonical_domain_invariant: boolean;
  y_upper_bound: number | null;
  regime: string;
};

export type ContinuousDiscreteSample = {
  step: number;
  t: number;
  exact_ode: number;
  euler: number | null;
  absolute_error: number | null;
};

export type ContinuousDiscreteResult = {
  x0: number;
  a: number;
  h: number;
  steps: number;
  r_eff: number;
  regime: string;
  escaped: boolean;
  escaped_step: number | null;
  overshoot_carrying_capacity: boolean;
  max_discretization_error: number | null;
  final_discretization_error: number | null;
  conjugation_max_discrepancy: number | null;
  samples: ContinuousDiscreteSample[];
  interpretation: string;
};

export type ScenarioId =
  | 'extinction'
  | 'carrying_capacity'
  | 'damped_overshoot'
  | 'two_year_cycle'
  | 'chaotic_outbreaks';

export type ScenarioMeta = {
  id: ScenarioId;
  name: string;
  r: number;
  x0: number;
  steps: number;
  description: string;
};

export type PopulationScenarioResult = {
  scenario: ScenarioId;
  name: string;
  description: string;
  r: number;
  x0: number;
  steps: number;
  equilibrium: number;
  equivalent_euler_ha: number;
  trajectory: {
    generation: number;
    population: number;
  }[];
};

export type FeigenbaumBifurcationResult = {
  reference_delta: number;
  reference_r_infinity: number;
  thresholds: {
    k: number;
    period_losing_stability: number;
    period_emerging: number;
    r: number;
    residual: number;
    source: string;
  }[];
  ratios: {
    k: number;
    period_triple: string;
    delta_k: number;
    absolute_error: number;
    relative_error_percent: number;
    step_width: number;
    estimated_r_infinity: number;
  }[];
  interpretation: string;
};

export type FeigenbaumSuperstableResult = {
  reference_delta: number;
  reference_r_infinity: number;
  superstable_points: {
    k: number;
    period: number;
    r: number;
    residual: number;
    source: string;
  }[];
  ratios: {
    k: number;
    periods: string;
    delta_k: number;
    absolute_error: number;
    relative_error_percent: number;
    interval_width: number;
    float64_roundoff_bound: number;
  }[];
  interpretation: string;
};

export type ControlStabilityRangeResult = {
  r: number;
  target: 'nonzero' | 'zero';
  x_star: number;
  uncontrolled_multiplier: number;
  uncontrolled_stable: boolean;
  k_min: number;
  k_max: number;
  k_optimal_deadbeat: number;
  stability_interval: [number, number];
};

export type ChaosControlSample = {
  step: number;
  x_controlled: number | null;
  x_uncontrolled: number;
  control_input: number;
  control_engaged: boolean;
  distance_to_target: number | null;
};

export type ChaosControlResult = {
  r: number;
  x0: number;
  k: number;
  mode: 'global' | 'local';
  target: 'nonzero' | 'zero';
  x_star: number;
  control_start: number;
  activation_radius: number | null;
  stability_interval: [number, number];
  controlled_multiplier: number;
  locally_stable_by_linearization: boolean;
  escaped_domain: boolean;
  escape_step: number | null;
  first_engaged_step: number | null;
  settling_step: number | null;
  final_distance: number | null;
  total_control_effort: number;
  effective_lyapunov: number | null;
  theoretical_controlled_lyapunov: number | null;
  samples: ChaosControlSample[];
  interpretation: string;
};

export type ControlGainSweepResult = {
  r: number;
  x0: number;
  mode: 'global' | 'local';
  analytical_stability_interval: [number, number];
  k_optimal_deadbeat: number;
  records: {
    k: number;
    controlled_multiplier: number;
    abs_multiplier: number;
    theoretically_stable: boolean;
    stabilized: boolean;
    escaped_domain: boolean;
    settling_step: number | null;
    total_control_effort: number;
    effective_lyapunov: number | null;
  }[];
};

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${base}/api/v1${path}`, options);
  if (!res.ok) {
    const body = await res.json().catch(() => null);
    throw new Error(
      typeof body?.detail === 'string' ? body.detail : `HTTP ${res.status}`,
    );
  }
  return res.json() as Promise<T>;
}

const post = <T>(path: string, data: unknown, signal?: AbortSignal) =>
  request<T>(path, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data),
    signal,
  });

export const api = {
  health: () => request<{ status: string }>('/health'),
  validation: (signal?: AbortSignal) =>
    request<ValidationSummary>('/research/validation', { signal }),
  fixed: (r: number, signal?: AbortSignal) =>
    request<{ r: number; fixed_points: FixedPoint[] }>(
      `/fixed-points?r=${r}`,
      { signal },
    ),
  period2: (r: number, signal?: AbortSignal) =>
    request<Cycle2>(`/period-2?r=${r}`, { signal }),
  detect: (r: number, signal?: AbortSignal) =>
    request<Detection>(`/period-detection?r=${r}&transient=3000`, { signal }),
  cobweb: (r: number, x0: number, steps: number, signal?: AbortSignal) =>
    post<CobwebResult>(
      '/cobweb-explorer',
      { r, x0, steps, curve_points: 401 },
      signal,
    ),
  bifurcation: (
    rMin: number,
    rMax: number,
    count: number,
    transient: number,
    samples: number,
    signal?: AbortSignal,
  ) =>
    post<BifurcationResult>(
      '/bifurcation',
      {
        r_min: rMin,
        r_max: rMax,
        r_count: count,
        x0: 0.271828,
        transient,
        samples_per_r: samples,
      },
      signal,
    ),
  precision: (r: number, x0: number, signal?: AbortSignal) =>
    post<PrecisionResult>(
      '/accuracy/precision',
      { r, x0, steps: 70, threshold: 0.01 },
      signal,
    ),
  transients: (r: number, period: number, signal?: AbortSignal) =>
    post<TransientResult>(
      '/accuracy/transients',
      { r, x0: 0.217, period, transients: [10, 30, 100, 300, 1000, 3000] },
      signal,
    ),

  // Continuous vs. discrete & population scenarios
  eulerMapping: (h: number, a: number, y0?: number, signal?: AbortSignal) => {
    const query = new URLSearchParams({
      h: String(h),
      a: String(a),
      ...(y0 === undefined ? {} : { y0: String(y0) }),
    });
    return request<EulerMappingResult>(`/euler-mapping?${query.toString()}`, {
      signal,
    });
  },
  continuousVsDiscrete: (
    x0: number,
    a: number,
    h: number,
    steps: number,
    signal?: AbortSignal,
  ) =>
    post<ContinuousDiscreteResult>(
      '/continuous-vs-discrete',
      { x0, a, h, steps },
      signal,
    ),
  scenarios: (signal?: AbortSignal) =>
    request<{ scenarios: ScenarioMeta[] }>('/scenarios', { signal }),
  populationScenario: (
    scenario: ScenarioId,
    overrides?: { r?: number; x0?: number; steps?: number },
    signal?: AbortSignal,
  ) =>
    post<PopulationScenarioResult>(
      '/population-scenario',
      { scenario, ...overrides },
      signal,
    ),

  // Feigenbaum universality
  feigenbaumBifurcation: (maxDoublings = 6, signal?: AbortSignal) =>
    request<FeigenbaumBifurcationResult>(
      `/feigenbaum/bifurcation?max_doublings=${maxDoublings}`,
      { signal },
    ),
  feigenbaumSuperstable: (maxK = 8, signal?: AbortSignal) =>
    request<FeigenbaumSuperstableResult>(
      `/feigenbaum/superstable?max_k=${maxK}`,
      { signal },
    ),

  // Chaos control
  controlStabilityRange: (
    r: number,
    target: 'nonzero' | 'zero' = 'nonzero',
    signal?: AbortSignal,
  ) =>
    request<ControlStabilityRangeResult>(
      `/control/stability-range?r=${r}&target=${target}`,
      { signal },
    ),
  controlSimulate: (
    params: {
      r: number;
      x0: number;
      k: number;
      steps: number;
      control_start: number;
      mode: 'global' | 'local';
      activation_radius: number;
      target?: 'nonzero' | 'zero';
      settling_tolerance?: number;
    },
    signal?: AbortSignal,
  ) => post<ChaosControlResult>('/control/simulate', params, signal),
  controlGainSweep: (
    params: {
      r: number;
      x0: number;
      k_min: number;
      k_max: number;
      k_count: number;
      steps: number;
      control_start: number;
      mode: 'global' | 'local';
      activation_radius: number;
    },
    signal?: AbortSignal,
  ) => post<ControlGainSweepResult>('/control/gain-sweep', params, signal),
};