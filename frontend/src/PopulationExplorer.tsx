import { useState } from 'react';
import {
  Activity,
  BookOpen,
  Info,
  SlidersHorizontal,
  TriangleAlert,
} from 'lucide-react';
import { api, type ScenarioId } from './lib/api';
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
        <small>{format ? format(min) : min}</small>
        <small>{format ? format(max) : max}</small>
      </span>
    </label>
  );
}

const EULER_PRESETS = [
  { h: 0.2, a: 1.0, steps: 60, label: 'h = 0.2 (Monotone)' },
  { h: 1.5, a: 1.0, steps: 20, label: 'h = 1.5 (Damped)' },
  { h: 2.2, a: 1.0, steps: 20, label: 'h = 2.2 (Period 2)' },
  { h: 2.9, a: 1.0, steps: 25, label: 'h = 2.9 (Chaotic)' },
  { h: 3.1, a: 1.0, steps: 15, label: 'h = 3.1 (Escape)' },
];

const SCENARIO_LIST: { id: ScenarioId; label: string }[] = [
  { id: 'extinction', label: 'Extinction (r = 0.7)' },
  { id: 'carrying_capacity', label: 'Smooth approach (r = 1.8)' },
  { id: 'damped_overshoot', label: 'Damped overshoot (r = 2.7)' },
  { id: 'two_year_cycle', label: '2-year cycle (r = 3.2)' },
  { id: 'chaotic_outbreaks', label: 'Chaotic outbreaks (r = 3.9)' },
];

export default function PopulationExplorer() {
  const [a, setA] = useState(1.0);
  const [h, setH] = useState(1.5);
  const [x0, setX0] = useState(0.2);
  const [steps, setSteps] = useState(20);
  const [scenario, setScenario] = useState<ScenarioId>('two_year_cycle');

  const comparison = useRemote(
    (signal) => api.continuousVsDiscrete(x0, a, h, steps, signal),
    [x0, a, h, steps],
  );

  const popScenario = useRemote(
    (signal) => api.populationScenario(scenario, undefined, signal),
    [scenario],
  );

  const data =
    comparison.loading || comparison.error ? undefined : comparison.data;
  const samples = data?.samples ?? [];
  const tMax = Math.max(h, steps * h);

  const finiteEulerVals = samples
    .map((s) => s.euler)
    .filter((v): v is number => v !== null && Number.isFinite(v));
  const yMaxPlot = Math.max(
    1.1,
    Math.ceil(Math.max(1, ...finiteEulerVals) * 10) / 10,
  );

  const trajectorySeries = [
    {
      label: 'Exact ODE x(t)',
      color: '#65d6c1',
      points: samples.map((s) => ({ x: s.t, y: s.exact_ode })),
    },
    {
      label: 'Explicit Euler yₙ',
      color: '#f4b76b',
      dashed: true,
      points: samples.map((s) => ({
        x: s.t,
        y: s.euler ?? NaN,
      })),
    },
  ];

  const errorPoints = samples
    .filter((s) => s.step > 0 && s.absolute_error !== null && s.absolute_error > 0)
    .map((s) => ({
      x: s.t,
      y: s.absolute_error as number,
    }));

  const logVals = errorPoints.map((p) => Math.log10(p.y));
  const errLogMin = logVals.length ? Math.floor(Math.min(-6, ...logVals)) : -6;
  const errLogMax = logVals.length ? Math.ceil(Math.max(0, ...logVals)) : 1;

  const scenData =
    popScenario.loading || popScenario.error ? undefined : popScenario.data;
  const scenSteps = scenData?.steps ?? 40;

  return (
    <>
      <header className="section-head">
        <div>
          <span className="eyebrow">CONTINUOUS VS. DISCRETE DYNAMICS</span>
          <h1>Population & Euler Discretization</h1>
          <p>
            Observe how finite time steps transform monotone continuous growth
            into oscillations and chaos via r<sub>eff</sub> = 1 + ha.
          </p>
        </div>
        <div className="formula">dx/dt = ax(1 − x) → r = 1 + ha</div>
      </header>

      {comparison.error && (
        <div className="error">
          <TriangleAlert size={16} />
          <div>
            API request failed: {comparison.error}
            <p>Check the parameters and make sure FastAPI is running.</p>
          </div>
        </div>
      )}

      {comparison.loading && (
        <span className="loading">Computing ODE and Euler trajectories…</span>
      )}

      <div className="plot-layout">
        <section className="panel control-panel">
          <div className="panel-title">
            <h2>Discretization parameters</h2>
            <SlidersHorizontal size={18} />
          </div>

          <ParameterSlider
            label="Intrinsic growth rate a"
            value={a}
            min={0.2}
            max={2.5}
            step={0.05}
            onChange={setA}
            format={(v) => v.toFixed(2)}
          />

          <ParameterSlider
            label="Euler step size h"
            value={h}
            min={0.05}
            max={3.2}
            step={0.05}
            onChange={setH}
            format={(v) => v.toFixed(2)}
          />

          <ParameterSlider
            label="Initial population x₀"
            value={x0}
            min={0.05}
            max={0.95}
            step={0.01}
            onChange={setX0}
            format={(v) => v.toFixed(2)}
          />

          <ParameterSlider
            label="Euler steps N"
            value={steps}
            min={10}
            max={80}
            step={5}
            onChange={setSteps}
          />

          <div className="metric">
            <span>Effective logistic parameter r</span>
            <strong
              style={{
                color:
                  1 + h * a > 4
                    ? '#f87171'
                    : 1 + h * a > 3
                      ? '#f4b76b'
                      : '#65d6c1',
              }}
            >
              {(1 + h * a).toFixed(3)}
            </strong>
            <small>r = 1 + ha (invariant iff r ≤ 4)</small>
          </div>

          <div className="divider" />
          <p className="hint-title">Step-size regimes (a = 1.0)</p>
          <div className="preset-row">
            {EULER_PRESETS.map((p) => (
              <button
                key={p.label}
                className={
                  Math.abs(h - p.h) < 1e-6 && Math.abs(a - p.a) < 1e-6
                    ? 'chip selected'
                    : 'chip'
                }
                onClick={() => {
                  setA(p.a);
                  setH(p.h);
                  setSteps(p.steps);
                }}
              >
                {p.label}
              </button>
            ))}
          </div>

          <div className="notice">
            <Info size={15} />
            <span>
              Even when y<sub>n</sub> overshoots carrying capacity K = 1, the
              affine scaling x<sub>n</sub> = (ha / (1 + ha)) y<sub>n</sub> maps
              it into [0, 1] whenever ha ≤ 3.
            </span>
          </div>
        </section>

        <section className="panel plot-panel">
          <div className="panel-title">
            <div>
              <h2>Continuous solution vs. Euler iterates</h2>
              <small>
                {data
                  ? `Regime: ${data.regime.replace(/_/g, ' ')}`
                  : 'Awaiting data'}
              </small>
            </div>
            <Activity size={18} />
          </div>

          {data && (
            <ChaosLineChart
              series={trajectorySeries}
              xMin={0}
              xMax={tMax}
              yMin={0}
              yMax={yMaxPlot}
              xLabel="Time t = nh"
              yLabel="Population x(t) / yₙ"
            />
          )}

          <p className="muted">
            The scalar autonomous ODE always converges monotonically to K = 1
            for x₀ ∈ (0, 1). Oscillations and chaos are artifacts of finite
            step discretization.
          </p>
        </section>
      </div>

      <div className="callouts">
        <div>
          <h3>Effective parameter r</h3>
          <strong>{data ? data.r_eff.toFixed(4) : '—'}</strong>
          <p>Conjugate canonical logistic parameter 1 + ha.</p>
        </div>

        <div>
          <h3>Max discretization error</h3>
          <strong>
            {data?.max_discretization_error != null
              ? data.max_discretization_error.toExponential(3)
              : '—'}
          </strong>
          <p>Peak difference max |yₙ − x(tₙ)| over [0, Nh].</p>
        </div>

        <div>
          <h3>Algebraic conjugacy check</h3>
          <strong style={{ color: '#65d6c1' }}>
            {data?.conjugation_max_discrepancy != null
              ? data.conjugation_max_discrepancy.toExponential(2)
              : data?.escaped
                ? `Escaped at n = ${data.escaped_step}`
                : '—'}
          </strong>
          <p>Discrepancy between Euler scheme and canonical map.</p>
        </div>
      </div>

      {/* Discretization error evolution */}
      <section className="panel">
        <div className="panel-title">
          <div>
            <h2>Discretization error evolution</h2>
            <small>Absolute error |yₙ − x(tₙ)| on logarithmic scale</small>
          </div>
          <span className="tag">Order O(h)</span>
        </div>

        {data && errorPoints.length > 0 && (
          <ChaosLineChart
            series={[
              {
                label: 'Discretization error |yₙ − x(tₙ)|',
                color: '#6fa6ff',
                points: errorPoints,
              },
            ]}
            xMin={0}
            xMax={tMax}
            yMin={errLogMin}
            yMax={errLogMax}
            logScale
            xLabel="Time t = nh"
            yLabel="Absolute error"
          />
        )}
      </section>

      {/* Biological population scenarios */}
      <section className="panel">
        <div className="panel-title">
          <div>
            <h2>Biological population scenarios</h2>
            <small>Discrete generation-to-generation dynamics</small>
          </div>
          <span className="tag">Ecological interpretation</span>
        </div>

        <div className="preset-row" style={{ marginBottom: '16px' }}>
          {SCENARIO_LIST.map((item) => (
            <button
              key={item.id}
              className={scenario === item.id ? 'chip selected' : 'chip'}
              onClick={() => setScenario(item.id)}
            >
              {item.label}
            </button>
          ))}
        </div>

        {popScenario.error && (
          <div className="error">Scenario failed: {popScenario.error}</div>
        )}

        {scenData && (
          <>
            <ChaosLineChart
              series={[
                {
                  label: `${scenData.name} (r = ${scenData.r})`,
                  color: '#65d6c1',
                  points: scenData.trajectory.map((pt) => ({
                    x: pt.generation,
                    y: pt.population,
                  })),
                },
                {
                  label: `Equilibrium x* = ${scenData.equilibrium.toFixed(3)}`,
                  color: '#f4b76b',
                  dashed: true,
                  points: [
                    { x: 0, y: scenData.equilibrium },
                    { x: scenSteps, y: scenData.equilibrium },
                  ],
                },
              ]}
              xMin={0}
              xMax={scenSteps}
              yMin={0}
              yMax={1}
              xLabel="Generation n"
              yLabel="Normalized population xₙ"
            />
            <div className="notice">
              <Info size={15} />
              <span>{scenData.description}</span>
            </div>
          </>
        )}
      </section>

      {/* Mathematical foundations */}
      <section className="panel">
        <div className="panel-title">
          <h2>Mathematical foundations</h2>
          <BookOpen size={18} />
        </div>

        <div className="layout-2">
          <div>
            <h3>1. Continuous logistic ODE</h3>
            <div className="formula">dx/dt = ax(1 − x)</div>
            <p className="muted">
              For x₀ ∈ (0, 1) and a {'>'} 0, the unique exact solution is strictly
              monotone and approaches K = 1 exponentially without oscillation:
            </p>
            <div className="formula">
              x(t) = 1 / [1 + ((1 − x₀)/x₀)e<sup>−at</sup>]
            </div>
          </div>

          <div>
            <h3>2. Explicit Euler conjugation</h3>
            <div className="formula">
              y<sub>n+1</sub> = y<sub>n</sub> + hay<sub>n</sub>(1 − y
              <sub>n</sub>)
            </div>
            <p className="muted">
              Applying the linear rescaling x<sub>n</sub> = (ha / (1 + ha))y
              <sub>n</sub> yields the canonical logistic map with r = 1 + ha.
              Invariance holds for 0 {'<'} ha ≤ 3; for ha {'>'} 3 trajectories
              diverge to −∞.
            </p>
          </div>
        </div>
      </section>
    </>
  );
}