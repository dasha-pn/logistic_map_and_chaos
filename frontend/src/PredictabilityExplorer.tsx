import { useState } from 'react';

import {
  Activity,
  BookOpen,
  Clock,
  Info,
  SlidersHorizontal,
  TriangleAlert,
} from 'lucide-react';

import { chaosApi } from './lib/chaosApi';
import { useRemote } from './lib/hooks';
import ChaosLineChart from './components/ChaosLineChart';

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
        <strong>{format ? format(value) : value}</strong>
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
        <small>{min}</small>
        <small>{max}</small>
      </span>
    </label>
  );
}

const PRESETS = [
  { r: 2.5, label: 'Stable' },
  { r: 3.2, label: 'Period 2' },
  { r: 3.83, label: 'Period 3 window' },
  { r: 3.9, label: 'Chaos' },
  { r: 4, label: 'Fully chaotic' },
];

const PRECISIONS = [3, 5, 7, 9, 11, 13];

const formatNumber = (value: number | null | undefined, digits = 2) =>
  value == null || !Number.isFinite(value) ? '—' : value.toFixed(digits);

export default function PredictabilityExplorer() {
  const [r, setR] = useState(3.9);
  const [x0, setX0] = useState(0.3);
  const [precision, setPrecision] = useState(6);
  const [threshold, setThreshold] = useState(0.01);
  const [steps, setSteps] = useState(60);

  const epsilon0 = 10 ** -precision;

  // Main experiment: predictability and observed perturbation.

  const result = useRemote(
    async (signal) => {
      const [prediction, sensitivity] = await Promise.all([
        chaosApi.predictability(r, x0, epsilon0, steps, threshold, signal),

        chaosApi.sensitivity(r, x0, epsilon0, steps, threshold, signal),
      ]);

      return {
        prediction,
        sensitivity,
      };
    },
    [r, x0, epsilon0, steps, threshold],
  );

  // Additional precision comparison.
  // Reuses the existing mathematical backend.

  const precisionStudy = useRemote(
    async (signal) => {
      return Promise.all(
        PRECISIONS.map(async (p) => {
          const data = await chaosApi.predictability(
            r,
            x0,
            10 ** -p,
            steps,
            threshold,
            signal,
          );

          return {
            precision: p,
            epsilon: 10 ** -p,
            ...data,
          };
        }),
      );
    },
    [r, x0, steps, threshold],
  );

  const data = result.loading || result.error ? undefined : result.data;

  const prediction = data?.prediction;
  const sensitivity = data?.sensitivity;

  const precisionData =
    precisionStudy.loading || precisionStudy.error
      ? []
      : (precisionStudy.data ?? []);

  const lambda = prediction?.lyapunov_exponent;

  const theoreticalHorizon = prediction?.theoretical_horizon;

  const observedHorizon = prediction?.observed_horizon;

  const linearHorizon = prediction?.linear_horizon;

  const lowerBound = prediction?.rigorous_lower_bound;

  const samples = sensitivity?.samples ?? [];

  const significantGrowth = lambda != null && lambda > 0;

  const additionalDigitGain =
    significantGrowth && lambda != null ? Math.log(10) / lambda : null;

  // ============================================
  // PERTURBATION EVOLUTION
  // ============================================

  const horizonSeries = [
    {
      label: 'Observed perturbation',
      color: '#6fa6ff',
      points: samples.map((p) => ({
        x: p.step,
        y: p.absolute_difference,
      })),
    },

    {
      label: 'Linear recurrence',
      color: '#65d6c1',
      dashed: true,
      points: samples.map((p) => ({
        x: p.step,
        y: Math.abs(p.linear_perturbation),
      })),
    },

    ...(lambda != null && sensitivity
      ? [
          {
            label: 'Lyapunov prediction',
            color: '#f4b76b',
            dashed: true,
            points: samples.map((p) => ({
              x: p.step,
              y:
                Math.abs(sensitivity.actual_epsilon0) *
                Math.exp(lambda * p.step),
            })),
          },
        ]
      : []),
  ];

  const positiveValues = horizonSeries
    .flatMap((series) => series.points.map((p) => p.y))
    .filter((value) => Number.isFinite(value) && value > 0);

  const logarithmicValues = positiveValues.map((value) => Math.log10(value));

  const logMin = Math.floor(
    Math.min(-precision, Math.log10(threshold), ...logarithmicValues),
  );

  const logMax = Math.max(1, Math.ceil(Math.max(0, ...logarithmicValues)));

  // ============================================
  // PRECISION STUDY
  // ============================================

  const precisionSeries = [
    {
      label: 'Theoretical horizon',
      color: '#6fa6ff',
      points: precisionData.map((p) => ({
        x: p.precision,
        y: p.theoretical_horizon ?? NaN,
      })),
    },

    {
      label: 'Observed horizon',
      color: '#f87171',
      points: precisionData.map((p) => ({
        x: p.precision,
        y: p.observed_horizon ?? NaN,
      })),
    },

    {
      label: 'Linear prediction',
      color: '#65d6c1',
      dashed: true,
      points: precisionData.map((p) => ({
        x: p.precision,
        y: p.linear_horizon ?? NaN,
      })),
    },

    {
      label: 'Rigorous lower bound',
      color: '#9cafc5',
      dashed: true,
      points: precisionData.map((p) => ({
        x: p.precision,
        y: p.rigorous_lower_bound ?? NaN,
      })),
    },
  ];

  const precisionYMax = Math.max(
    10,
    ...precisionSeries.flatMap((series) =>
      series.points.map((p) => p.y).filter(Number.isFinite),
    ),
  );

  const roundedPrecisionYMax = Math.ceil(precisionYMax / 10) * 10;

  const horizonText = (
    value: number | null | undefined,
    digits = 2,
    missing = 'Not reached',
  ) => {
    if (!prediction) return '—';

    if (value == null) return missing;

    return value.toFixed(digits);
  };

  return (
    <>
      {/* HEADER */}

      <header className="section-head">
        <div>
          <span className="eyebrow">LIMITS OF DETERMINISTIC PREDICTION</span>

          <h1>Predictability Horizon</h1>

          <p>
            Investigate how initial uncertainty and the Lyapunov exponent
            determine the limits of reliable prediction.
          </p>
        </div>

        <div className="formula">T ≈ ln(Δ / |ε₀|) / λ</div>
      </header>

      {/* API STATUS */}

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
        <span className="loading">Computing predictability horizon…</span>
      )}

      {/* MAIN CONTROLS AND GRAPH */}

      <div className="plot-layout">
        <section className="panel control-panel">
          <div className="panel-title">
            <h2>Prediction parameters</h2>
            <SlidersHorizontal size={18} />
          </div>

          <ParameterSlider
            label="Growth parameter r"
            value={r}
            min={2.5}
            max={4}
            step={0.001}
            onChange={setR}
            format={(v) => v.toFixed(3)}
          />

          <ParameterSlider
            label="Initial state x₀"
            value={x0}
            min={0.01}
            max={0.99}
            step={0.01}
            onChange={setX0}
            format={(v) => v.toFixed(2)}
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
            <span>Initial uncertainty ε₀</span>

            <strong>{epsilon0.toExponential(0)}</strong>

            <small>ε₀ = 10⁻ᵖ</small>
          </div>

          <ParameterSlider
            label="Admissible error Δ"
            value={threshold}
            min={0.001}
            max={0.1}
            step={0.001}
            onChange={setThreshold}
            format={(v) => v.toFixed(3)}
          />

          <ParameterSlider
            label="Observation steps"
            value={steps}
            min={10}
            max={80}
            step={10}
            onChange={setSteps}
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
              setThreshold(0.01);
              setSteps(60);
            }}
          >
            Reset parameters
          </button>

          <div className="notice">
            <Info size={15} />

            <span>
              The prediction horizon is estimated using the mathematical results
              from the Python backend.
            </span>
          </div>
        </section>

        {/* MAIN PREDICTABILITY PLOT */}

        <section className="panel plot-panel">
          <div className="panel-title">
            <div>
              <h2>Predictability horizon</h2>

              <small>Mathematical prediction vs observed error</small>
            </div>

            <Clock size={20} />
          </div>

          {data && (
            <ChaosLineChart
              series={horizonSeries}
              xMin={0}
              xMax={steps}
              yMin={logMin}
              yMax={logMax}
              logScale
              xLabel="Iteration n"
              yLabel="Absolute prediction error"
              threshold={threshold}
              crossing={observedHorizon}
            />
          )}

          <p className="muted">
            The horizontal amber line represents the admissible error threshold.
            The vertical red line marks the first observed crossing.
          </p>

          <div className="metric-grid">
            <div className="metric">
              <span>Lyapunov exponent</span>

              <strong
                style={{
                  color:
                    lambda == null
                      ? undefined
                      : lambda > 0
                        ? '#f87171'
                        : '#65d6c1',
                }}
              >
                {formatNumber(lambda, 6)}
              </strong>

              <small>Average exponential growth rate</small>
            </div>

            <div className="metric">
              <span>Prediction error</span>

              <strong>
                {formatNumber(prediction?.absolute_prediction_error, 3)}
              </strong>

              <small>|T theoretical − T observed|</small>
            </div>
          </div>
        </section>
      </div>

      {/* HORIZON RESULTS */}

      <div className="callouts">
        <div>
          <h3>Theoretical horizon</h3>

          <strong style={{ color: '#6fa6ff' }}>
            {horizonText(theoreticalHorizon, 3, 'Not applicable')}
          </strong>

          <p>Exponential growth approximation.</p>
        </div>

        <div>
          <h3>Linear horizon</h3>

          <strong style={{ color: '#65d6c1' }}>
            {horizonText(linearHorizon, 0)}
          </strong>

          <p>First crossing in the linear recurrence.</p>
        </div>

        <div>
          <h3>Observed horizon</h3>

          <strong style={{ color: '#f87171' }}>
            {horizonText(observedHorizon, 0)}
          </strong>

          <p>First crossing in the true trajectory difference.</p>
        </div>

        <div>
          <h3>Rigorous lower bound</h3>

          <strong>{horizonText(lowerBound, 3, 'Not available')}</strong>

          <p>Lower bound on the first crossing time.</p>
        </div>
      </div>

      {/* INTERPRETATION */}

      {prediction && (
        <section className="panel">
          <div className="panel-title">
            <h2>Mathematical interpretation</h2>
            <Activity size={18} />
          </div>

          {significantGrowth ? (
            <div className="notice">
              <Info size={16} />

              <span>
                The positive Lyapunov exponent indicates average exponential
                expansion of small perturbations. The theoretical horizon is an
                approximation, not an exact first-crossing time.
              </span>
            </div>
          ) : (
            <div className="notice">
              <Info size={16} />

              <span>
                A positive finite Lyapunov exponent is required for the
                exponential horizon estimate. Nevertheless, a transient
                perturbation may cross the threshold even in an asymptotically
                contracting regime.
              </span>
            </div>
          )}

          <p className="muted">
            A missing observed or linear horizon means that the selected
            threshold was not reached within the observation interval.
          </p>
        </section>
      )}

      {/* PRECISION STUDY */}

      <section className="panel">
        <div className="panel-title">
          <div>
            <h2>Initial precision vs predictability</h2>

            <small>
              How additional decimal digits affect the prediction horizon
            </small>
          </div>

          <span className="tag">Precision analysis</span>
        </div>

        {precisionStudy.loading && (
          <span className="loading">Computing precision comparison…</span>
        )}

        {precisionStudy.error && (
          <div className="error">
            Precision analysis failed: {precisionStudy.error}
          </div>
        )}

        {precisionData.length > 0 && (
          <ChaosLineChart
            series={precisionSeries}
            xMin={3}
            xMax={13}
            yMin={0}
            yMax={roundedPrecisionYMax}
            xLabel="Initial precision p"
            yLabel="Predictability horizon T"
          />
        )}

        <div className="metric-grid">
          <div className="metric">
            <span>Gain per additional decimal digit</span>

            <strong>{formatNumber(additionalDigitGain, 3)}</strong>

            <small>Iterations · theoretical estimate</small>
          </div>

          <div className="metric">
            <span>Exact slope for r = 4</span>

            <strong>{(Math.log(10) / Math.log(2)).toFixed(6)}</strong>

            <small>log₂(10) ≈ 3.322</small>
          </div>
        </div>

        <div className="notice">
          <Info size={15} />

          <span>
            Increasing the precision extends the theoretical prediction horizon
            only logarithmically with respect to the initial uncertainty. It
            does not eliminate chaotic sensitivity.
          </span>
        </div>

        {/* PRECISION RESULTS TABLE */}

        <div className="table-wrap">
          <table>
            <thead>
              <tr>
                <th>Precision p</th>
                <th>Initial ε₀</th>
                <th>Theoretical T</th>
                <th>Linear T</th>
                <th>Observed T</th>
                <th>Lower bound</th>
              </tr>
            </thead>

            <tbody>
              {precisionData.map((p) => (
                <tr key={p.precision}>
                  <td>{p.precision}</td>

                  <td>{p.epsilon.toExponential(0)}</td>

                  <td>{formatNumber(p.theoretical_horizon, 3)}</td>

                  <td>{p.linear_horizon ?? '—'}</td>

                  <td>{p.observed_horizon ?? '—'}</td>

                  <td>{formatNumber(p.rigorous_lower_bound, 3)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        <p className="muted">
          Missing points are omitted from the graph. A dash denotes an
          unavailable estimate or a threshold not reached.
        </p>
      </section>

      {/* FINITE-TIME LYAPUNOV EXPONENT */}

      <section className="panel">
        <div className="panel-title">
          <div>
            <h2>Finite-time Lyapunov exponent</h2>

            <small>Local expansion along the trajectory</small>
          </div>

          <Activity size={18} />
        </div>

        {prediction &&
          (() => {
            const points = prediction.finite_time_exponents.map((p) => ({
              x: p.step,
              y: p.finite_time_exponent ?? NaN,
            }));

            const finiteValues = points.map((p) => p.y).filter(Number.isFinite);

            const lower = Math.floor(Math.min(-1, ...finiteValues));

            const upper = Math.ceil(Math.max(1, ...finiteValues));

            return (
              <ChaosLineChart
                series={[
                  {
                    label: 'Finite-time exponent',
                    color: '#65d6c1',
                    points,
                  },
                  ...(lambda != null
                    ? [
                        {
                          label: 'Long-run estimate',
                          color: '#f4b76b',
                          dashed: true,
                          points: [
                            { x: 0, y: lambda },
                            { x: steps, y: lambda },
                          ],
                        },
                      ]
                    : []),
                ]}
                xMin={0}
                xMax={steps}
                yMin={lower}
                yMax={upper}
                xLabel="Iteration n"
                yLabel="Finite-time exponent"
              />
            );
          })()}

        <p className="muted">
          Finite-time expansion rates fluctuate along the trajectory. This
          explains why the actual threshold crossing may differ from the
          asymptotic Lyapunov prediction.
        </p>
      </section>

      {/* MATHEMATICAL FOUNDATIONS */}

      <section className="panel">
        <div className="panel-title">
          <h2>Mathematical foundations</h2>
          <BookOpen size={18} />
        </div>

        <h3>1. Exponential error growth</h3>

        <p>
          In the linear regime, the magnitude of a sufficiently small
          perturbation can be approximated by:
        </p>

        <div className="formula">
          |εₙ| ≈ |ε₀|e<sup>λn</sup>
        </div>

        <p>Let Δ denote the maximum admissible prediction error.</p>

        <div className="formula">
          Δ ≈ |ε₀|e<sup>λT</sup>
        </div>

        <div className="divider" />

        <h3>2. Derivation of the theoretical horizon</h3>

        <p>
          Dividing by the initial uncertainty and taking the natural logarithm
          gives:
        </p>

        <div className="formula">ln(Δ / |ε₀|) ≈ λT</div>

        <p>Therefore, for λ &gt; 0 and Δ &gt; |ε₀|:</p>

        <div className="formula">T ≈ (1 / λ) ln(Δ / |ε₀|)</div>

        <div className="divider" />

        <h3>3. Rigorous lower bound</h3>

        <p>From the global Lipschitz estimate for the logistic map:</p>

        <div className="formula">|εₙ| ≤ rⁿ|ε₀|</div>

        <p>If a threshold crossing occurs, then:</p>

        <div className="formula">Δ ≤ rᵀ|ε₀|</div>

        <p>For r &gt; 1 and Δ &gt; |ε₀|, this implies:</p>

        <div className="formula">T ≥ ln(Δ / |ε₀|) / ln(r)</div>

        <p className="muted">
          This is a rigorous lower estimate rather than an asymptotic
          prediction. Since the observed crossing occurs at an integer
          iteration, its integer lower bound is the ceiling of this expression.
        </p>

        <div className="divider" />

        <h3>4. Dependence on initial precision</h3>

        <p>Suppose the initial uncertainty is ε₀ = 10⁻ᵖ.</p>

        <div className="formula">T(p) ≈ [ln(Δ) + p ln(10)] / λ</div>

        <p>Hence the theoretical gain from one additional decimal digit is:</p>

        <div className="formula">T(p + 1) − T(p) ≈ ln(10) / λ</div>

        <div className="divider" />

        <h3>5. Exact result for r = 4</h3>

        <p>
          For almost every initial condition at r = 4, the asymptotic Lyapunov
          exponent equals ln 2.
        </p>

        <div className="formula">λ = ln 2</div>

        <div className="formula">ln(10) / ln(2) ≈ 3.321928</div>

        <div className="notice">
          <Info size={16} />

          <span>
            Each additional decimal digit provides approximately 3.32 more
            predictable iterations in the theoretical exponential model at r =
            4. Consequently, improving initial precision cannot remove the
            fundamental limitations of deterministic prediction.
          </span>
        </div>
      </section>
    </>
  );
}
