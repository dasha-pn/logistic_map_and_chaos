import { useState } from 'react';

import {
  Activity,
  BookOpen,
  Info,
  SlidersHorizontal,
  TriangleAlert,
} from 'lucide-react';

import { chaosApi } from './lib/chaosApi';
import { useRemote } from './lib/hooks';
import ChaosLineChart from './components/ChaosLineChart';
import LorenzAttractor from './components/LorenzAttractor';

type SliderProps = {
  label: string;
  value: number;
  min: number;
  max: number;
  step: number;
  onChange: (value: number) => void;
  format?: (value: number) => string;
};

function ParameterSlider({
  label,
  value,
  min,
  max,
  step,
  onChange,
  format,
}: SliderProps) {
  return (
    <label className="slider-row">
      <span>
        <b>{label}</b>

        <strong>{format ? format(value) : value.toString()}</strong>
      </span>

      <input
        type="range"
        min={min}
        max={max}
        step={step}
        value={value}
        onChange={(e) => onChange(Number(e.target.value))}
      />

      <span className="range">
        <small>{format ? format(min) : min}</small>
        <small>{format ? format(max) : max}</small>
      </span>
    </label>
  );
}

const PRESETS = [
  { r: 2.5, label: 'Fixed point' },
  { r: 3.2, label: 'Period 2' },
  { r: 3.83, label: 'Period 3 window' },
  { r: 3.9, label: 'Chaos' },
  { r: 4, label: 'Fully chaotic' },
];

const scientific = (value: number) => value.toExponential(3);

export default function ButterflyExplorer() {
  const [r, setR] = useState(3.9);
  const [x0, setX0] = useState(0.3);

  const [precision, setPrecision] = useState(6);
  const [steps, setSteps] = useState(60);
  const [threshold, setThreshold] = useState(0.01);

  const [showLinear, setShowLinear] = useState(true);
  const [showNonlinear, setShowNonlinear] = useState(true);
  const [showBound, setShowBound] = useState(false);

  const epsilon0 = 10 ** -precision;

  const result = useRemote(
    (signal) => chaosApi.sensitivity(r, x0, epsilon0, steps, threshold, signal),
    [r, x0, epsilon0, steps, threshold],
  );

  const data = result.loading || result.error ? undefined : result.data;

  const samples = data?.samples ?? [];

  const crossing = data?.first_threshold_crossing;

  const maximumDifference = samples.length
    ? Math.max(...samples.map((p) => p.absolute_difference))
    : null;

  const trajectorySeries = [
    {
      label: 'Original trajectory',
      color: '#6fa6ff',
      points: samples.map((p) => ({
        x: p.step,
        y: p.original,
      })),
    },
    {
      label: 'Perturbed trajectory',
      color: '#f4b76b',
      dashed: true,
      points: samples.map((p) => ({
        x: p.step,
        y: p.perturbed,
      })),
    },
  ];

  const differenceSeries = [
    {
      label: 'Direct difference',
      color: '#6fa6ff',
      dashed: false,
      points: samples.map((p) => ({
        x: p.step,
        y: p.absolute_difference,
      })),
    },
    ...(showNonlinear
      ? [
          {
            label: 'Exact nonlinear recurrence',
            color: '#65d6c1',
            dashed: true,
            points: samples.map((p) => ({
              x: p.step,
              y: Math.abs(p.nonlinear_perturbation),
            })),
          },
        ]
      : []),
    ...(showLinear
      ? [
          {
            label: 'Linear approximation',
            color: '#f87171',
            dashed: true,
            points: samples.map((p) => ({
              x: p.step,
              y: Math.abs(p.linear_perturbation),
            })),
          },
        ]
      : []),
    ...(showBound
      ? [
          {
            label: 'Rigorous upper bound',
            color: '#9cafc5',
            dashed: true,
            points: samples.map((p) => ({
              x: p.step,
              y: p.global_bound,
            })),
          },
        ]
      : []),
  ];

  const positiveValues = differenceSeries
    .flatMap((item) => item.points.map((p) => p.y))
    .filter((value) => value > 0 && Number.isFinite(value));

  const logValues = positiveValues.map((value) => Math.log10(value));

  const logMin = Math.floor(
    Math.min(-precision, Math.log10(threshold), ...logValues),
  );

  const logMax = Math.max(1, Math.ceil(Math.max(0, ...logValues)));

  return (
    <>
      {/* Page header */}

      <header className="section-head">
        <div>
          <span className="eyebrow">SENSITIVITY TO INITIAL CONDITIONS</span>

          <h1>Butterfly Effect Explorer</h1>

          <p>
            Discover how nearly identical initial conditions can lead to
            dramatically different trajectories.
          </p>
        </div>

        <div className="formula">
          εₙ ≈ ε₀e<sup>λn</sup>
        </div>
      </header>

      {/* API status */}

      {result.error && (
        <div className="error">
          <TriangleAlert size={16} />

          <div>
            API request failed: {result.error}
            <p>Check the parameters and make sure FastAPI is running.</p>
          </div>
        </div>
      )}

      {result.loading && (
        <span className="loading">Computing perturbed trajectories…</span>
      )}

      <LorenzAttractor />

      <div className="plot-layout">
        {/* Control panel */}

        <section className="panel control-panel">
          <div className="panel-title">
            <h2>Initial conditions</h2>
            <SlidersHorizontal size={18} />
          </div>

          <ParameterSlider
            label="Growth parameter r"
            value={r}
            min={2.5}
            max={4}
            step={0.001}
            onChange={setR}
            format={(value) => value.toFixed(3)}
          />

          <ParameterSlider
            label="Initial state x₀"
            value={x0}
            min={0.01}
            max={0.99}
            step={0.01}
            onChange={setX0}
            format={(value) => value.toFixed(2)}
          />

          <ParameterSlider
            label="Initial precision p"
            value={precision}
            min={3}
            max={13}
            step={1}
            onChange={setPrecision}
          />

          <div className="metric">
            <span>Initial perturbation ε₀</span>

            <strong>{epsilon0.toExponential(0)}</strong>

            <small>ε₀ = 10⁻ᵖ</small>
          </div>

          <ParameterSlider
            label="Number of iterations"
            value={steps}
            min={10}
            max={80}
            step={10}
            onChange={setSteps}
          />

          <ParameterSlider
            label="Error threshold Δ"
            value={threshold}
            min={0.001}
            max={0.1}
            step={0.001}
            onChange={setThreshold}
            format={(value) => value.toFixed(3)}
          />

          <div className="divider" />

          <p className="hint-title">Dynamic regimes</p>

          <div className="preset-row">
            {PRESETS.map((preset) => (
              <button
                key={preset.r}
                className={r === preset.r ? 'chip selected' : 'chip'}
                onClick={() => setR(preset.r)}
              >
                {preset.label}
              </button>
            ))}
          </div>

          <div className="divider" />

          <button
            className="secondary"
            onClick={() => {
              setR(3.9);
              setX0(0.3);
              setPrecision(6);
              setSteps(60);
              setThreshold(0.01);
              setShowLinear(true);
              setShowNonlinear(true);
              setShowBound(false);
            }}
          >
            Reset parameters
          </button>

          <div className="notice">
            <Info size={15} />

            <span>
              Both trajectories are calculated independently on the Python
              backend.
            </span>
          </div>
        </section>

        {/* Main trajectory plot */}

        <section className="panel plot-panel">
          <div className="panel-title">
            <div>
              <h2>Two nearby trajectories</h2>

              <small>x̃₀ = x₀ + ε₀</small>
            </div>

            <Activity size={18} />
          </div>

          {data && (
            <ChaosLineChart
              series={trajectorySeries}
              xMin={0}
              xMax={steps}
              yMin={0}
              yMax={1}
              xLabel="Iteration n"
              yLabel="State xₙ"
              crossing={crossing}
            />
          )}

          <p className="muted">
            Even though both trajectories follow exactly the same deterministic
            equation, a small difference in their initial states may grow
            significantly.
          </p>

          {data && (
            <div className="metric-grid">
              <div className="metric">
                <span>Original initial state</span>

                <strong>{data.x0.toFixed(13)}</strong>
              </div>

              <div className="metric">
                <span>Perturbed initial state</span>

                <strong>{(data.x0 + data.actual_epsilon0).toFixed(13)}</strong>
              </div>
            </div>
          )}
        </section>
      </div>

      {/* Numerical results */}

      <div className="callouts">
        <div>
          <h3>Actual initial difference</h3>

          <strong>
            {data ? scientific(Math.abs(data.actual_epsilon0)) : '—'}
          </strong>

          <p>Difference represented in floating-point arithmetic.</p>
        </div>

        <div>
          <h3>First threshold crossing</h3>

          <strong
            style={{
              color: crossing != null ? '#f87171' : undefined,
            }}
          >
            {!data ? '—' : crossing == null ? 'Not reached' : `n = ${crossing}`}
          </strong>

          <p>First iteration where |εₙ| ≥ Δ.</p>
        </div>

        <div>
          <h3>Maximum separation</h3>

          <strong>
            {maximumDifference == null ? '—' : maximumDifference.toFixed(6)}
          </strong>

          <p>Largest observed distance between the trajectories.</p>
        </div>
      </div>

      {/* Difference comparison */}

      <section className="panel">
        <div className="panel-title">
          <div>
            <h2>Evolution of the perturbation</h2>

            <small>Direct, nonlinear and linear methods</small>
          </div>

          <span className="tag">Logarithmic scale</span>
        </div>

        <div className="preset-row">
          <button
            className={showNonlinear ? 'chip selected' : 'chip'}
            aria-pressed={showNonlinear}
            onClick={() => setShowNonlinear((value) => !value)}
          >
            {showNonlinear ? 'Hide' : 'Show'} nonlinear
          </button>

          <button
            className={showLinear ? 'chip selected' : 'chip'}
            aria-pressed={showLinear}
            onClick={() => setShowLinear((value) => !value)}
          >
            {showLinear ? 'Hide' : 'Show'} linear
          </button>

          <button
            className={showBound ? 'chip selected' : 'chip'}
            aria-pressed={showBound}
            onClick={() => setShowBound((value) => !value)}
          >
            {showBound ? 'Hide' : 'Show'} global bound
          </button>
        </div>

        {data && (
          <ChaosLineChart
            series={differenceSeries}
            xMin={0}
            xMax={steps}
            yMin={logMin}
            yMax={logMax}
            logScale
            xLabel="Iteration n"
            yLabel="Absolute perturbation |εₙ|"
            threshold={threshold}
            crossing={crossing}
          />
        )}

        <div className="notice">
          <Info size={15} />

          <span>
            The linear approximation is reliable only while the perturbation
            remains sufficiently small. The true distance is bounded by 1,
            whereas the linear approximation may grow beyond this interval. Zero
            values are omitted on the logarithmic scale.
          </span>
        </div>
      </section>

      {/* Numerical validation */}

      <section className="panel">
        <div className="panel-title">
          <h2>Numerical validation</h2>

          <span className="tag">Exact vs approximate</span>
        </div>

        <div className="metric-grid">
          <div className="metric">
            <span>Maximum nonlinear discrepancy</span>

            <strong>
              {data ? scientific(data.max_nonlinear_discrepancy) : '—'}
            </strong>

            <small>Difference caused by numerical rounding</small>
          </div>

          <div className="metric">
            <span>Maximum bound violation</span>

            <strong
              style={{
                color: data?.max_bound_violation === 0 ? '#65d6c1' : undefined,
              }}
            >
              {data ? scientific(data.max_bound_violation) : '—'}
            </strong>

            <small>Verification of the rigorous inequality</small>
          </div>
        </div>

        <div className="table-wrap">
          <table>
            <thead>
              <tr>
                <th>Iteration n</th>
                <th>Direct εₙ</th>
                <th>Nonlinear εₙ</th>
                <th>Linear εₙ</th>
              </tr>
            </thead>

            <tbody>
              {samples
                .filter(
                  (p) =>
                    p.step % 10 === 0 ||
                    p.step === crossing ||
                    p.step === steps,
                )
                .map((p) => (
                  <tr key={p.step}>
                    <td>{p.step}</td>

                    <td>{scientific(p.direct_perturbation)}</td>

                    <td>{scientific(p.nonlinear_perturbation)}</td>

                    <td>{scientific(p.linear_perturbation)}</td>
                  </tr>
                ))}
            </tbody>
          </table>
        </div>
      </section>

      {/* Mathematical explanation */}

      <section className="panel">
        <div className="panel-title">
          <h2>Mathematical foundations</h2>

          <BookOpen size={18} />
        </div>

        <h3>1. Definition of the perturbation</h3>

        <p>Consider two trajectories generated by the same logistic map:</p>

        <div className="formula">xₙ₊₁ = rxₙ(1 − xₙ)</div>

        <div className="formula">x̃ₙ₊₁ = rx̃ₙ(1 − x̃ₙ)</div>

        <p>Their difference at iteration n is:</p>

        <div className="formula">εₙ = x̃ₙ − xₙ</div>

        <div className="divider" />

        <h3>2. Exact nonlinear perturbation equation</h3>

        <p>Substituting x̃ₙ = xₙ + εₙ and expanding the logistic map gives:</p>

        <div className="formula">εₙ₊₁ = r(1 − 2xₙ)εₙ − rεₙ²</div>

        <p>
          This equation is exact in real arithmetic and describes the complete
          evolution of the perturbation.
        </p>

        <div className="divider" />

        <h3>3. Linear approximation</h3>

        <p>
          For sufficiently small perturbations, the quadratic term can be
          neglected:
        </p>

        <div className="formula">εₙ₊₁ ≈ r(1 − 2xₙ)εₙ</div>

        <p>
          The one-step linearization error is quadratic in the perturbation:
        </p>

        <div className="formula">|Rₙ| = rεₙ² ≤ 4εₙ²</div>

        <div className="divider" />

        <h3>4. Global upper bound</h3>

        <p>
          Since the logistic map is Lipschitz continuous on [0, 1] with
          Lipschitz constant r:
        </p>

        <div className="formula">|εₙ| ≤ min(1, rⁿ|ε₀|)</div>

        <p>
          The true distance cannot exceed 1 because both trajectories remain in
          the invariant interval [0, 1].
        </p>

        <div className="divider" />

        <h3>5. The butterfly effect</h3>

        <div className="formula">
          |εₙ| ≈ |ε₀|e<sup>λn</sup>
        </div>

        <p>
          When the Lyapunov exponent is positive, sufficiently small
          perturbations typically grow exponentially on average while the linear
          approximation remains valid.
        </p>

        <p>
          Consequently, a deterministic system can become practically
          unpredictable even though its governing equation is fully known.
        </p>

        <div className="notice">
          <Info size={15} />

          <span>
            Temporary divergence does not necessarily establish asymptotic
            chaos. In a periodic window, trajectories may separate during the
            transient before approaching an attracting periodic orbit.
          </span>
        </div>
      </section>
    </>
  );
}
