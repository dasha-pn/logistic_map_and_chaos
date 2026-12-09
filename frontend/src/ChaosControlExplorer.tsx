import { useState } from 'react';
import {
  Activity,
  BookOpen,
  Info,
  SlidersHorizontal,
  Target,
  TriangleAlert,
} from 'lucide-react';
import { api } from './lib/api';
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

export default function ChaosControlExplorer() {
  const [r, setR] = useState(3.9);
  const [x0, setX0] = useState(0.3);
  const [k, setK] = useState(1.9);
  const [controlStart, setControlStart] = useState(20);
  const [radius, setRadius] = useState(0.15);
  const [mode, setMode] = useState<'local' | 'global'>('local');
  const [steps, setSteps] = useState(70);

  const stability = useRemote(
    (signal) => api.controlStabilityRange(r, 'nonzero', signal),
    [r],
  );

  const simulation = useRemote(
    (signal) =>
      api.controlSimulate(
        {
          r,
          x0,
          k,
          steps,
          control_start: Math.min(controlStart, steps),
          mode,
          activation_radius: radius,
          target: 'nonzero',
        },
        signal,
      ),
    [r, x0, k, steps, controlStart, mode, radius],
  );

  const sweep = useRemote(
    (signal) =>
      api.controlGainSweep(
        {
          r,
          x0,
          k_min: Math.max(-1, r - 3.6),
          k_max: r - 0.4,
          k_count: 55,
          steps: 120,
          control_start: 20,
          mode: 'local',
          activation_radius: radius,
        },
        signal,
      ),
    [r, x0, radius],
  );

  const sim =
    simulation.loading || simulation.error ? undefined : simulation.data;
  const stab =
    stability.loading || stability.error ? undefined : stability.data;
  const sweepData = sweep.loading || sweep.error ? undefined : sweep.data;

  const samples = sim?.samples ?? [];
  const xStar = sim?.x_star ?? 1 - 1 / r;

  const trajectorySeries = [
    {
      label: 'Uncontrolled trajectory',
      color: '#f87171',
      dashed: true,
      points: samples.map((s) => ({ x: s.step, y: s.x_uncontrolled })),
    },
    {
      label: `Controlled trajectory (k = ${k.toFixed(2)})`,
      color: '#6fa6ff',
      points: samples.map((s) => ({
        x: s.step,
        y: s.x_controlled ?? NaN,
      })),
    },
    {
      label: `Target x* = ${xStar.toFixed(4)}`,
      color: '#65d6c1',
      dashed: true,
      points: [
        { x: 0, y: xStar },
        { x: steps, y: xStar },
      ],
    },
  ];

  const convergenceSeries = [
    {
      label: 'Tracking error |xₙ − x*|',
      color: '#6fa6ff',
      points: samples.map((s) => ({
        x: s.step,
        y:
          s.distance_to_target !== null && s.distance_to_target > 0
            ? s.distance_to_target
            : NaN,
      })),
    },
    {
      label: 'Control input |uₙ|',
      color: '#f4b76b',
      dashed: true,
      points: samples.map((s) => ({
        x: s.step,
        y: Math.abs(s.control_input) > 0 ? Math.abs(s.control_input) : NaN,
      })),
    },
  ];

  const convValues = convergenceSeries
    .flatMap((s) => s.points.map((p) => p.y))
    .filter((v) => Number.isFinite(v) && v > 0);
  const logConvMin = convValues.length
    ? Math.floor(Math.min(-12, ...convValues.map((v) => Math.log10(v))))
    : -12;
  const logConvMax = convValues.length
    ? Math.ceil(Math.max(0, ...convValues.map((v) => Math.log10(v))))
    : 0;

  const sweepRecords = sweepData?.records ?? [];
  const kSweepMin = sweepRecords.length ? sweepRecords[0].k : 0.3;
  const kSweepMax = sweepRecords.length
    ? sweepRecords[sweepRecords.length - 1].k
    : 3.5;

  const sweepSeries = [
    {
      label: 'Controlled multiplier |μ_ctrl(k)| = |2 − r + k|',
      color: '#6fa6ff',
      points: sweepRecords.map((rec) => ({
        x: rec.k,
        y: rec.abs_multiplier,
      })),
    },
    {
      label: 'Stability boundary |μ| = 1',
      color: '#f87171',
      dashed: true,
      points: [
        { x: kSweepMin, y: 1.0 },
        { x: kSweepMax, y: 1.0 },
      ],
    },
  ];

  const kDeadbeat = stab?.k_optimal_deadbeat ?? r - 2;

  return (
    <>
      <header className="section-head">
        <div>
          <span className="eyebrow">STABILIZATION OF UNSTABLE EQUILIBRIA</span>
          <h1>Chaos Control Explorer</h1>
          <p>
            Stabilize an unstable fixed point embedded in a chaotic attractor
            using small proportional feedback perturbations.
          </p>
        </div>
        <div className="formula">
          x<sub>n+1</sub> = rx<sub>n</sub>(1 − x<sub>n</sub>) + k(x
          <sub>n</sub> − x*)
        </div>
      </header>

      {simulation.error && (
        <div className="error">
          <TriangleAlert size={16} />
          <div>
            API request failed: {simulation.error}
            <p>Check the parameters and make sure FastAPI is running.</p>
          </div>
        </div>
      )}

      {simulation.loading && (
        <span className="loading">Simulating feedback control…</span>
      )}

      <div className="plot-layout">
        <section className="panel control-panel">
          <div className="panel-title">
            <h2>Controller parameters</h2>
            <SlidersHorizontal size={18} />
          </div>

          <ParameterSlider
            label="Growth parameter r"
            value={r}
            min={3.1}
            max={4.0}
            step={0.01}
            onChange={(newR) => {
              setR(newR);
              setK(Number((newR - 2).toFixed(2)));
            }}
            format={(v) => v.toFixed(2)}
          />

          <ParameterSlider
            label="Initial state x₀"
            value={x0}
            min={0.05}
            max={0.95}
            step={0.01}
            onChange={setX0}
            format={(v) => v.toFixed(2)}
          />

          <ParameterSlider
            label="Feedback gain k"
            value={k}
            min={-0.5}
            max={3.5}
            step={0.05}
            onChange={setK}
            format={(v) => v.toFixed(2)}
          />

          <ParameterSlider
            label="Control activation step"
            value={controlStart}
            min={0}
            max={50}
            step={5}
            onChange={setControlStart}
          />

          {mode === 'local' && (
            <ParameterSlider
              label="Activation radius |x − x*|"
              value={radius}
              min={0.02}
              max={0.5}
              step={0.01}
              onChange={setRadius}
              format={(v) => v.toFixed(2)}
            />
          )}

          <ParameterSlider
            label="Simulation steps"
            value={steps}
            min={30}
            max={120}
            step={10}
            onChange={setSteps}
          />

          <div className="divider" />
          <p className="hint-title">Activation strategy</p>
          <div className="preset-row">
            <button
              className={mode === 'local' ? 'chip selected' : 'chip'}
              onClick={() => setMode('local')}
            >
              Local (OGY-style)
            </button>
            <button
              className={mode === 'global' ? 'chip selected' : 'chip'}
              onClick={() => setMode('global')}
            >
              Global feedback
            </button>
          </div>

          <div className="divider" />
          <p className="hint-title">Controller presets</p>
          <div className="preset-row">
            <button
              className="chip"
              onClick={() => {
                setMode('local');
                setK(Number(kDeadbeat.toFixed(2)));
              }}
            >
              Deadbeat (k = {kDeadbeat.toFixed(2)})
            </button>
            <button
              className="chip"
              onClick={() => {
                setMode('local');
                setK(Number((kDeadbeat - 0.6).toFixed(2)));
              }}
            >
              Under-damped
            </button>
            <button
              className="chip"
              onClick={() => {
                setMode('local');
                setK(0.3);
              }}
            >
              Unstable gain
            </button>
            <button
              className="chip"
              onClick={() => {
                setR(3.9);
                setX0(0.05);
                setK(1.9);
                setControlStart(0);
                setMode('global');
              }}
            >
              Global escape demo
            </button>
          </div>

          <div className="notice">
            <Info size={15} />
            <span>
              In local mode, the controller waits until chaotic ergodicity
              brings xₙ inside |xₙ − x*| {'<'} {radius.toFixed(2)}, preventing
              escape outside [0, 1].
            </span>
          </div>
        </section>

        <section className="panel plot-panel">
          <div className="panel-title">
            <div>
              <h2>Controlled vs. uncontrolled orbit</h2>
              <small>
                {sim?.escaped_domain
                  ? `Escaped [0, 1] at step n = ${sim.escape_step}`
                  : sim?.settling_step != null
                    ? `Settled at step n = ${sim.settling_step}`
                    : 'Awaiting capture or outside stability range'}
              </small>
            </div>
            <Target size={18} />
          </div>

          {sim && (
            <ChaosLineChart
              series={trajectorySeries}
              xMin={0}
              xMax={steps}
              yMin={0}
              yMax={1}
              xLabel="Iteration n"
              yLabel="State xₙ"
            />
          )}

          <p className="muted">
            Before control engages (n {'<'} {controlStart}), both trajectories
            coincide. Once captured, tiny feedback perturbations lock the state
            onto the unstable equilibrium x*.
          </p>
        </section>
      </div>

      <div className="callouts">
        <div>
          <h3>Target equilibrium x*</h3>
          <strong>{xStar.toFixed(6)}</strong>
          <p>Unstable fixed point 1 − 1/r with f'(x*) = 2 − r.</p>
        </div>

        <div>
          <h3>Controlled multiplier</h3>
          <strong
            style={{
              color:
                sim && Math.abs(sim.controlled_multiplier) < 1
                  ? '#65d6c1'
                  : '#f87171',
            }}
          >
            {sim ? sim.controlled_multiplier.toFixed(4) : '—'}
          </strong>
          <p>
            Stable iff k ∈ ({stab ? stab.k_min.toFixed(2) : '—'},{' '}
            {stab ? stab.k_max.toFixed(2) : '—'}).
          </p>
        </div>

        <div>
          <h3>Cumulative control effort</h3>
          <strong>
            {sim ? sim.total_control_effort.toExponential(3) : '—'}
          </strong>
          <p>Total feedback energy Σ |uₙ| expended.</p>
        </div>
      </div>

      {/* Exponential error & control effort decay */}
      <div className="layout-2">
        <section className="panel">
          <div className="panel-title">
            <div>
              <h2>Convergence & control effort decay</h2>
              <small>Tracking error |xₙ − x*| and perturbation |uₙ|</small>
            </div>
            <span className="tag">Logarithmic scale</span>
          </div>

          {sim && convValues.length > 0 && (
            <ChaosLineChart
              series={convergenceSeries}
              xMin={0}
              xMax={steps}
              yMin={logConvMin}
              yMax={logConvMax}
              logScale
              xLabel="Iteration n"
              yLabel="Magnitude"
            />
          )}
        </section>

        <section className="panel">
          <div className="panel-title">
            <div>
              <h2>Feedback gain stability range</h2>
              <small>Controlled multiplier modulus |2 − r + k|</small>
            </div>
            <Activity size={18} />
          </div>

          {sweepData && sweepRecords.length > 0 && (
            <ChaosLineChart
              series={sweepSeries}
              xMin={kSweepMin}
              xMax={kSweepMax}
              yMin={0}
              yMax={1.7}
              xLabel="Feedback gain k"
              yLabel="|μ_ctrl(k)|"
            />
          )}
        </section>
      </div>

      {/* Mathematical foundations */}
      <section className="panel">
        <div className="panel-title">
          <h2>Mathematical foundations</h2>
          <BookOpen size={18} />
        </div>

        <p>
          At the nonzero equilibrium x* = 1 − 1/r, the uncontrolled derivative is
          f<sub>r</sub>'(x*) = 2 − r, which satisfies |f<sub>r</sub>
          '(x*)| {'>'} 1 for all r {'>'} 3. Adding linear state feedback u
          <sub>n</sub> = k(x<sub>n</sub> − x*) shifts the local multiplier to:
        </p>

        <div className="formula">
          μ<sub>ctrl</sub> = f<sub>r</sub>'(x*) + k = 2 − r + k
        </div>

        <p className="muted">
          Local asymptotic stability holds if and only if |2 − r + k| {'<'} 1,
          i.e. r − 3 {'<'} k {'<'} r − 1. Choosing the deadbeat gain k
          <sub>opt</sub> = r − 2 sets μ<sub>ctrl</sub> = 0, achieving
          superexponential local convergence while u<sub>n</sub> → 0.
        </p>
      </section>
    </>
  );
}