const base = (import.meta.env.VITE_API_URL ?? '')
  .replace(/\/$/, '');

export type LyapunovResult = {
  r: number;
  x0: number;
  iterations: number;
  transient: number;
  lyapunov_exponent: number | null;
  classification: string;
  critical_derivative_encountered: boolean;
};

export type SpectrumResult = {
  r_values: number[];
  lyapunov_values: (number | null)[];
  classifications: string[];
  iterations: number;
  transient: number;
  x0: number;
};

export type SensitivitySample = {
  step: number;
  original: number;
  perturbed: number;
  direct_perturbation: number;
  nonlinear_perturbation: number;
  linear_perturbation: number;
  absolute_difference: number;
  nonlinear_discrepancy: number;
  linear_discrepancy: number;
  quadratic_remainder: number;
  global_bound: number;
  derivative: number;
};

export type SensitivityResult = {
  r: number;
  x0: number;
  requested_epsilon0: number;
  actual_epsilon0: number;
  steps: number;
  threshold: number;
  first_threshold_crossing: number | null;
  max_nonlinear_discrepancy: number;
  max_bound_violation: number;
  samples: SensitivitySample[];
};

export type PredictabilityResult = {
  r: number;
  x0: number;
  epsilon0: number;
  threshold: number;
  steps: number;
  lyapunov_exponent: number | null;
  theoretical_horizon: number | null;
  linear_horizon: number | null;
  observed_horizon: number | null;
  rigorous_lower_bound: number | null;
  absolute_prediction_error: number | null;
  finite_time_exponents: {
    step: number;
    finite_time_exponent: number | null;
  }[];
};

async function post<T>(
  path: string,
  data: unknown,
  signal?: AbortSignal
): Promise<T> {
  const response = await fetch(
    `${base}/api/v1/chaos${path}`,
    {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(data),
      signal,
    }
  );

  if (!response.ok) {
    const body = await response.json().catch(() => null);

    throw new Error(
      typeof body?.detail === 'string'
        ? body.detail
        : `HTTP ${response.status}`
    );
  }

  return response.json() as Promise<T>;
}

export const chaosApi = {
  lyapunov: (
    r: number,
    x0: number,
    iterations = 10000,
    transient = 1000,
    signal?: AbortSignal
  ) =>
    post<LyapunovResult>(
      '/lyapunov',
      { r, x0, iterations, transient },
      signal
    ),

  spectrum: (
    rMin = 2.5,
    rMax = 4,
    rCount = 1000,
    x0 = 0.3,
    iterations = 2000,
    transient = 1000,
    signal?: AbortSignal
  ) =>
    post<SpectrumResult>(
      '/lyapunov-spectrum',
      {
        r_min: rMin,
        r_max: rMax,
        r_count: rCount,
        x0,
        iterations,
        transient,
      },
      signal
    ),

  sensitivity: (
    r: number,
    x0: number,
    epsilon0 = 1e-6,
    steps = 60,
    threshold = 0.01,
    signal?: AbortSignal
  ) =>
    post<SensitivityResult>(
      '/sensitivity',
      { r, x0, epsilon0, steps, threshold },
      signal
    ),

  predictability: (
    r: number,
    x0: number,
    epsilon0 = 1e-6,
    steps = 100,
    threshold = 0.01,
    signal?: AbortSignal
  ) =>
    post<PredictabilityResult>(
      '/predictability',
      {
        r,
        x0,
        epsilon0,
        steps,
        threshold,
        iterations: 20000,
        transient: 3000,
      },
      signal
    ),
};