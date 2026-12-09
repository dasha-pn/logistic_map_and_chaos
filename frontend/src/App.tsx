import { useEffect, useState } from 'react';
import {
  Activity,
  ArrowUpRight,
  BookOpen,
  CheckCircle2,
  ChevronRight,
  GitBranch,
  Info,
  Layers3,
  Play,
  Pause,
  RefreshCw,
  Server,
  SlidersHorizontal,
  Target,
  TriangleAlert,
} from 'lucide-react';
import { api } from './lib/api';
import { useRemote } from './lib/hooks';
import { BifurcationCanvas, CobwebChart, LineChart } from './components/Charts';
import LyapunovExplorer from './LyapunovExplorer';
import ButterflyExplorer from './ButterflyExplorer';
import PredictabilityExplorer from './PredictabilityExplorer';
import PopulationExplorer from './PopulationExplorer';
import FeigenbaumExplorer from './FeigenbaumExplorer';
import ChaosControlExplorer from './ChaosControlExplorer';
import './style.css';

type Tab =
  | 'overview'
  | 'bifurcation'
  | 'cobweb'
  | 'accuracy'
  | 'validation'
  | 'lyapunov'
  | 'butterfly'
  | 'predictability'
  | 'population'
  | 'feigenbaum'
  | 'control';

const n = (x: number, d = 5) => (Number.isFinite(x) ? x.toFixed(d) : '—');

function Slider({
  label,
  value,
  min,
  max,
  step = 0.01,
  onChange,
  format,
}: {
  label: string;
  value: number;
  min: number;
  max: number;
  step?: number;
  onChange: (x: number) => void;
  format?: (x: number) => string;
}) {
  return (
    <label className="slider-row">
      <span>
        <b>{label}</b>
        <strong>
          {format ? format(value) : value.toFixed(step >= 1 ? 0 : 3)}
        </strong>
      </span>
      <input
        type="range"
        min={min}
        max={max}
        step={step}
        value={value}
        onChange={(e) => onChange(+e.target.value)}
      />
      <span className="range">
        <small>{min}</small>
        <small>{max}</small>
      </span>
    </label>
  );
}

function Notice({ text }: { text: string }) {
  return (
    <div className="notice">
      <Info size={15} />
      <span>{text}</span>
    </div>
  );
}

function RemoteStatus({
  loading,
  error,
}: {
  loading: boolean;
  error?: string;
}) {
  return error ? (
    <div className="error">
      <TriangleAlert size={16} />
      <div>
        API request failed: {error}
        <p>Start FastAPI at 127.0.0.1:8000, then retry.</p>
      </div>
    </div>
  ) : loading ? (
    <span className="loading">Updating data…</span>
  ) : null;
}

const PANELS: {
  key: Tab;
  title: string;
  sub: string;
  icon: typeof Activity;
}[] = [
  {
    key: 'overview',
    title: 'Overview',
    sub: 'Mathematical foundations',
    icon: Layers3,
  },
  {
    key: 'bifurcation',
    title: 'Bifurcation',
    sub: 'Parameter space',
    icon: GitBranch,
  },
  { key: 'cobweb', title: 'Cobweb', sub: 'Iteration geometry', icon: Target },
  {
    key: 'accuracy',
    title: 'Accuracy Lab',
    sub: 'Numerical validation',
    icon: Activity,
  },
  {
    key: 'validation',
    title: 'Research Results',
    sub: 'Theory vs numerics',
    icon: CheckCircle2,
  },
  {
    key: 'lyapunov',
    title: 'Lyapunov Explorer',
    sub: 'Chaos & stability',
    icon: Activity,
  },
  {
    key: 'butterfly',
    title: 'Butterfly Effect',
    sub: 'Sensitivity to initial conditions',
    icon: Activity,
  },
  {
    key: 'predictability',
    title: 'Predictability Horizon',
    sub: 'Limits of prediction',
    icon: Activity,
  },
  {
    key: 'population',
    title: 'Population & ODE',
    sub: 'Continuous vs discrete',
    icon: Layers3,
  },
  {
    key: 'feigenbaum',
    title: 'Feigenbaum Scaling',
    sub: 'Period-doubling universality',
    icon: GitBranch,
  },
  {
    key: 'control',
    title: 'Chaos Control',
    sub: 'Feedback stabilization',
    icon: Target,
  },
];

function Overview() {
  const [r, setR] = useState(3.2);
  const fixed = useRemote((s) => api.fixed(r, s), [r]);
  const cycle = useRemote((s) => api.period2(r, s), [r]);
  const detect = useRemote((s) => api.detect(r, s), [r]);
  return (
    <>
      <header className="section-head">
        <div>
          <span className="eyebrow">MATHEMATICAL FOUNDATION</span>
          <h1>Understand the logistic map</h1>
          <p>
            Explore equilibria, periodic cycles and the transition from
            stability to chaos.
          </p>
        </div>
        <div className="formula">
          x<sub>n+1</sub> = rx<sub>n</sub>(1 − x<sub>n</sub>)
        </div>
      </header>
      <div className="layout-2">
        <section className="panel">
          <div className="panel-title">
            <h2>Model parameters</h2>
            <SlidersHorizontal size={18} />
          </div>
          <Slider
            label="Growth parameter (r)"
            value={r}
            min={0}
            max={4}
            step={0.001}
            onChange={setR}
          />
          <div className="preset-row">
            {[2.5, 3, 3.2, 3.5, 3.9].map((v) => (
              <button key={v} className="chip" onClick={() => setR(v)}>
                r = {v}
              </button>
            ))}
          </div>
          <Notice text="State space [0, 1] is invariant for 0 ≤ r ≤ 4. Results are computed on the Python backend." />
        </section>
        <section className="panel">
          <div className="panel-title">
            <h2>System diagnosis</h2>
            <Activity size={18} />
          </div>
          <RemoteStatus
            loading={fixed.loading || cycle.loading || detect.loading}
            error={fixed.error || cycle.error || detect.error}
          />
          <div className="metric-grid">
            <div className="metric">
              <span>Detected period</span>
              <strong>{detect.data?.period ?? '—'}</strong>
              <small>Finite-trajectory diagnostic</small>
            </div>
            <div className="metric">
              <span>Period-2 multiplier</span>
              <strong>
                {cycle.data?.multiplier == null
                  ? '—'
                  : n(cycle.data.multiplier, 4)}
              </strong>
              <small>{cycle.data?.classification ?? 'Not available'}</small>
            </div>
          </div>
        </section>
      </div>
      <section className="panel">
        <div className="panel-title">
          <h2>Fixed points & local stability</h2>
          <span className="tag">Analytical</span>
        </div>
        <div className="table-wrap">
          <table>
            <thead>
              <tr>
                <th>Fixed point x*</th>
                <th>Derivative f'(x*)</th>
                <th>Classification</th>
              </tr>
            </thead>
            <tbody>
              {fixed.data?.fixed_points.map((p, i) => (
                <tr key={i}>
                  <td>{n(p.x, 6)}</td>
                  <td>{n(p.multiplier, 5)}</td>
                  <td>
                    <span
                      className={`state ${
                        p.classification.includes('attracting')
                          ? 'stable'
                          : 'unstable'
                      }`}
                    >
                      {p.classification.replace(/_/g, ' ')}
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        <p className="muted">
          When |f'(x*)| = 1, nonlinear analysis is required. At r = 3, x*
          = 2/3 remains locally attracting; the two-cycle is distinct only for r{' '}
          {'>'} 3.
        </p>
      </section>
      <div className="callouts">
        <div>
          <BookOpen size={20} />
          <h3>First bifurcation</h3>
          <strong>r = 3</strong>
          <p>
            Loss of hyperbolicity of the nonzero fixed point; period doubling
            begins.
          </p>
        </div>
        <div>
          <GitBranch size={20} />
          <h3>Second bifurcation</h3>
          <strong>1 + √6 ≈ 3.44949</strong>
          <p>
            Period-2 multiplier reaches −1 and stability is lost beyond this
            threshold.
          </p>
        </div>
        <div>
          <Target size={20} />
          <h3>Advanced cycles</h3>
          <strong>4 → 8 → 16</strong>
          <p>Numerically identified successive period-doubling thresholds.</p>
        </div>
      </div>
    </>
  );
}

function Bifurcation() {
  const [rMin, setMin] = useState(2.5),
    [rMax, setMax] = useState(4),
    [rCount, setCount] = useState(900),
    [trans, setTrans] = useState(1200),
    [samples, setSamples] = useState(100);
  const [applied, setApplied] = useState({
    rMin: 2.5,
    rMax: 4,
    rCount: 900,
    trans: 1200,
    samples: 100,
  });
  const [error, setError] = useState('');
  const result = useRemote(
    (s) =>
      api.bifurcation(
        applied.rMin,
        applied.rMax,
        applied.rCount,
        applied.trans,
        applied.samples,
        s,
      ),
    [applied],
  );
  const run = () => {
    if (rMin >= rMax) {
      setError('Minimum r must be less than maximum r.');
      return;
    }
    if (rCount * samples > 500000) {
      setError('Total points must not exceed 500,000.');
      return;
    }
    setError('');
    setApplied({ rMin, rMax, rCount, trans, samples });
  };
  return (
    <>
      <header className="section-head">
        <div>
          <span className="eyebrow">PARAMETER SPACE</span>
          <h1>Bifurcation Explorer</h1>
          <p>
            Discover period-doubling and chaotic windows through long-term orbit
            samples.
          </p>
        </div>
        <div className="header-pill">Canvas rendering · up to 500k points</div>
      </header>
      <div className="plot-layout">
        <section className="panel control-panel">
          <div className="panel-title">
            <h2>Plot controls</h2>
            <SlidersHorizontal size={18} />
          </div>
          <Slider
            label="Minimum r"
            value={rMin}
            min={0}
            max={3.95}
            step={0.01}
            onChange={setMin}
          />
          <Slider
            label="Maximum r"
            value={rMax}
            min={0.05}
            max={4}
            step={0.01}
            onChange={setMax}
          />
          <Slider
            label="Parameter samples"
            value={rCount}
            min={100}
            max={2000}
            step={100}
            onChange={setCount}
            format={(v) => v.toString()}
          />
          <Slider
            label="Transient iterations"
            value={trans}
            min={0}
            max={5000}
            step={100}
            onChange={setTrans}
            format={(v) => v.toString()}
          />
          <Slider
            label="Orbit tail per r"
            value={samples}
            min={20}
            max={200}
            step={20}
            onChange={setSamples}
            format={(v) => v.toString()}
          />
          <button className="primary" onClick={run}>
            <RefreshCw size={16} /> Generate diagram
          </button>
          {error && <p className="validation">{error}</p>}
          <div className="divider" />
          <p className="hint-title">Zoom to region</p>
          <div className="preset-row">
            {[
              { label: 'Full', a: 2.5, b: 4 },
              { label: 'Cascade', a: 3, b: 3.6 },
              { label: 'Chaos', a: 3.55, b: 4 },
              { label: 'Detail', a: 3.54, b: 3.58 },
            ].map((p) => (
              <button
                className="chip"
                key={p.label}
                onClick={() => {
                  setMin(p.a);
                  setMax(p.b);
                  setError('');
                  setApplied({ ...applied, rMin: p.a, rMax: p.b });
                }}
              >
                {p.label}
              </button>
            ))}
          </div>
        </section>
        <section className="panel plot-panel">
          <div className="panel-title">
            <div>
              <h2>Long-term dynamics</h2>
              <small>
                {result.data
                  ? `${result.data.total_points.toLocaleString()} plotted points`
                  : 'Awaiting data'}
              </small>
            </div>
            <span className="legend">
              <i /> Orbit samples
            </span>
          </div>
          <RemoteStatus loading={result.loading} error={result.error} />
          {result.data && (
            <BifurcationCanvas
              rValues={result.data.r_values}
              xValues={result.data.x_values}
              rMin={result.data.r_min}
              rMax={result.data.r_max}
            />
          )}
          <p className="muted">
            Dashed orange lines mark analytically and numerically identified
            thresholds. Finite post-transient samples do not prove chaos.
          </p>
        </section>
      </div>
      <div className="callouts">
        <div>
          <h3>Period-2 loses stability</h3>
          <strong>3.449489743</strong>
        </div>
        <div>
          <h3>Period-4 loses stability</h3>
          <strong>3.544090360</strong>
        </div>
        <div>
          <h3>Period-8 loses stability</h3>
          <strong>3.564407266</strong>
        </div>
        <div>
          <h3>Period-16 loses stability</h3>
          <strong>3.568759420</strong>
        </div>
      </div>
    </>
  );
}

function Cobweb() {
  const [r, setR] = useState(3.2),
    [x0, setX0] = useState(0.2),
    [steps, setSteps] = useState(25),
    [visible, setVisible] = useState(10),
    [playing, setPlaying] = useState(false);
  const result = useRemote((s) => api.cobweb(r, x0, steps, s), [r, x0, steps]);
  useEffect(() => {
    setPlaying(false);
    setVisible(Math.min(10, steps));
  }, [r, x0, steps]);
  useEffect(() => {
    if (!playing) return;
    const id = window.setInterval(
      () =>
        setVisible((v) => {
          if (v >= steps) {
            setPlaying(false);
            return v;
          }
          return v + 1;
        }),
      420,
    );
    return () => window.clearInterval(id);
  }, [playing, steps]);
  return (
    <>
      <header className="section-head">
        <div>
          <span className="eyebrow">ITERATION GEOMETRY</span>
          <h1>Cobweb Explorer</h1>
          <p>
            Watch each vertical and horizontal step on the parabola and
            diagonal.
          </p>
        </div>
        <div className="formula">
          (x<sub>n</sub>, x<sub>n</sub>) → (x<sub>n</sub>, x<sub>n+1</sub>)
        </div>
      </header>
      <div className="plot-layout">
        <section className="panel control-panel">
          <div className="panel-title">
            <h2>Simulation</h2>
            <SlidersHorizontal size={18} />
          </div>
          <Slider
            label="Growth r"
            value={r}
            min={0}
            max={4}
            step={0.01}
            onChange={setR}
          />
          <Slider
            label="Initial state x₀"
            value={x0}
            min={0.01}
            max={0.99}
            step={0.01}
            onChange={setX0}
          />
          <Slider
            label="Total iterations"
            value={steps}
            min={1}
            max={80}
            step={1}
            onChange={setSteps}
            format={(v) => v.toString()}
          />
          <div className="divider" />
          <Slider
            label="Visible steps"
            value={visible}
            min={0}
            max={steps}
            step={1}
            onChange={(v) => {
              setPlaying(false);
              setVisible(v);
            }}
            format={(v) => v.toString()}
          />
          <div className="button-row">
            <button
              className="primary"
              onClick={() => {
                if (visible >= steps) setVisible(0);
                setPlaying((v) => !v);
              }}
            >
              {playing ? <Pause size={16} /> : <Play size={16} />}{' '}
              {playing ? 'Pause' : 'Play'}
            </button>
            <button
              className="secondary"
              onClick={() => {
                setPlaying(false);
                setVisible(0);
              }}
            >
              <RefreshCw size={16} /> Reset
            </button>
          </div>
          <div className="divider" />
          <div className="preset-row">
            {[
              { label: 'Fixed', r: 2.5 },
              { label: '2-cycle', r: 3.2 },
              { label: '4-cycle', r: 3.5 },
              { label: 'Chaotic', r: 3.9 },
            ].map((p) => (
              <button key={p.label} className="chip" onClick={() => setR(p.r)}>
                {p.label}
              </button>
            ))}
          </div>
        </section>
        <section className="panel plot-panel">
          <div className="panel-title">
            <h2>Iteration diagram</h2>
            <span className="legend">
              <i style={{ background: '#f4b76b' }} /> Cobweb path
            </span>
          </div>
          <RemoteStatus loading={result.loading} error={result.error} />
          {result.data && (
            <CobwebChart
              curve={result.data.curve}
              diagonal={result.data.diagonal}
              segments={result.data.segments}
              visible={visible}
            />
          )}
          <div className="chart-footer">
            <span>Blue: y = rx(1 − x)</span>
            <span>Dashed: y = x</span>
            <span>Amber: orbit path</span>
          </div>
        </section>
      </div>
      <section className="panel">
        <div className="panel-title">
          <h2>Orbit timeline</h2>
          <span className="tag">
            {visible}/{steps} iterations
          </span>
        </div>
        {result.data && (
          <LineChart
            points={result.data.trajectory
              .slice(0, visible + 1)
              .map((y, x) => ({ x, y }))}
            xMin={0}
            xMax={steps}
            yMin={0}
            yMax={1}
            xLabel="Iteration n"
            yLabel="Population xₙ"
          />
        )}
        <Notice text="A cobweb is the geometrical encoding of xₙ₊₁ = f(xₙ). The trajectory is computed by Python, not by the browser." />
      </section>
    </>
  );
}

function Accuracy() {
  const [r, setR] = useState(4),
    [x0, setX0] = useState(0.2),
    [period, setPeriod] = useState(2);
  const precision = useRemote((s) => api.precision(r, x0, s), [r, x0]);
  const trans = useRemote((s) => api.transients(3.2, period, s), [period]);
  return (
    <>
      <header className="section-head">
        <div>
          <span className="eyebrow">NUMERICAL VALIDATION</span>
          <h1>Accuracy Lab</h1>
          <p>
            Test transient convergence and the impact of floating-point rounding
            on computed orbits.
          </p>
        </div>
        <div className="header-pill">Reproducible diagnostics</div>
      </header>
      <div className="layout-2">
        <section className="panel">
          <div className="panel-title">
            <h2>Precision divergence</h2>
            <Activity size={18} />
          </div>
          <Slider
            label="Parameter r"
            value={r}
            min={0}
            max={4}
            step={0.01}
            onChange={setR}
          />
          <Slider
            label="Initial state x₀"
            value={x0}
            min={0.01}
            max={0.99}
            step={0.01}
            onChange={setX0}
          />
          <RemoteStatus loading={precision.loading} error={precision.error} />
          <div className="metric">
            <span>First difference ≥ 0.01</span>
            <strong>
              {precision.data?.first_threshold_crossing == null
                ? 'Not reached'
                : `n = ${precision.data.first_threshold_crossing}`}
            </strong>
          </div>
          {precision.data && (
            <LineChart
              points={precision.data.samples.map((p) => ({
                x: p.step,
                y: p.absolute_difference,
              }))}
              xMin={0}
              xMax={70}
              yMin={0}
              yMax={1}
              xLabel="Iteration n"
              yLabel="Absolute difference"
            />
          )}
          <p className="muted">
            Compare float32 vs float64. The first crossing depends on the
            initial value and implementation.
          </p>
        </section>
        <section className="panel">
          <div className="panel-title">
            <h2>Transient convergence</h2>
            <Target size={18} />
          </div>
          <p className="muted">
            Fixed experiment: r = 3.2, x₀ = 0.217. Test return defects for
            selected candidate periods.
          </p>
          <div className="preset-row">
            {[1, 2, 4, 8, 16].map((p) => (
              <button
                key={p}
                className={p === period ? 'chip selected' : 'chip'}
                onClick={() => setPeriod(p)}
              >
                p = {p}
              </button>
            ))}
          </div>
          <RemoteStatus loading={trans.loading} error={trans.error} />
          {trans.data && (
            <LineChart
              points={trans.data.measurements.map((m) => ({
                x: m.transient,
                y: m.max_return_error,
              }))}
              xMin={0}
              xMax={3000}
              yMin={-16}
              yMax={0}
              xLabel="Discarded iterations N"
              yLabel="Max return defect"
              logScale
            />
          )}
          <Notice text="A small return defect does not establish a primitive period. Multiples of a smaller cycle can also yield small defects." />
        </section>
      </div>
    </>
  );
}

function Validation() {
  const report = useRemote((signal) => api.validation(signal), []);
  return (
    <>
      <header className="section-head">
        <div>
          <span className="eyebrow">REPRODUCIBLE RESEARCH</span>
          <h1>Theory vs. numerical evidence</h1>
          <p>
            Compare analytically derived and numerically solved thresholds with
            independently detected stable periods.
          </p>
        </div>
        <div className="header-pill">Reproducible validation</div>
      </header>
      <RemoteStatus loading={report.loading} error={report.error} />
      {report.data && (
        <>
          <div className="callouts">
            <div>
              <h3>Regime consistency</h3>
              <strong>
                {report.data.all_regimes_match
                  ? '5 / 5 match'
                  : 'Check results'}
              </strong>
              <p>
                Observed primitive periods versus predicted attracting windows.
              </p>
            </div>
            <div>
              <h3>Transient</h3>
              <strong>{report.data.transient.toLocaleString()}</strong>
              <p>Discarded iterations per experiment.</p>
            </div>
            <div>
              <h3>Numeric tolerance</h3>
              <strong>{report.data.tolerance.toExponential(0)}</strong>
              <p>Period-detection tolerance.</p>
            </div>
          </div>
          <section className="panel">
            <div className="panel-title">
              <h2>Successive period-doubling thresholds</h2>
              <span className="tag">Analytical + numerical</span>
            </div>
            <div className="table-wrap">
              <table>
                <thead>
                  <tr>
                    <th>Period losing stability</th>
                    <th>Critical r</th>
                    <th>Method</th>
                    <th>Equation residual</th>
                  </tr>
                </thead>
                <tbody>
                  {report.data.thresholds.map((t) => (
                    <tr key={t.period_losing_stability}>
                      <td>{t.period_losing_stability}</td>
                      <td>{n(t.r, 9)}</td>
                      <td>{t.method}</td>
                      <td>{t.residual.toExponential(2)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
            <p className="muted">
              At r = 3, the fixed point loses hyperbolicity; near each later
              threshold the cycle multiplier reaches −1. A small residual alone
              does not prove the bifurcation rigorously.
            </p>
          </section>
          <section className="panel">
            <div className="panel-title">
              <h2>Numerical verification within stable windows</h2>
              <span className="tag">Independent trajectory check</span>
            </div>
            <div className="table-wrap">
              <table>
                <thead>
                  <tr>
                    <th>r</th>
                    <th>Expected period</th>
                    <th>Detected</th>
                    <th>Multiplier</th>
                    <th>Agreement</th>
                  </tr>
                </thead>
                <tbody>
                  {report.data.regimes.map((t) => (
                    <tr key={t.r}>
                      <td>{t.r}</td>
                      <td>{t.predicted_period}</td>
                      <td>{t.observed_period ?? '—'}</td>
                      <td>{t.multiplier == null ? '—' : n(t.multiplier, 6)}</td>
                      <td>
                        <span
                          className={
                            'state ' + (t.matched ? 'stable' : 'unstable')
                          }
                        >
                          {t.matched ? 'Matched' : 'Investigate'}
                        </span>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
            <Notice text={report.data.interpretation} />
          </section>
        </>
      )}
    </>
  );
}

export default function App() {
  const [tab, setTab] = useState<Tab>('overview');
  const [health, setHealth] = useState<'online' | 'offline' | 'checking'>(
    'checking',
  );
  useEffect(() => {
    api
      .health()
      .then(() => setHealth('online'))
      .catch(() => setHealth('offline'));
  }, []);
  const selected = PANELS.find((p) => p.key === tab)!;
  return (
    <div className="part1-lab">
      <aside className="sidebar">
        <div className="brand">
          <span className="brand-mark">
            <Activity size={22} />
          </span>
          <div>
            <strong>CHAOS LAB</strong>
            <small>MATHEMATICAL EXPLORER</small>
          </div>
        </div>
        <p className="nav-label">DYNAMICAL SYSTEMS</p>
        <nav>
          {PANELS.map((p) => {
            const Icon = p.icon;
            return (
              <button
                key={p.key}
                className={`nav-item ${tab === p.key ? 'active' : ''}`}
                onClick={() => setTab(p.key)}
              >
                <Icon size={18} />
                <span>
                  {p.title}
                  <small>{p.sub}</small>
                </span>
                {tab === p.key && <ChevronRight size={16} />}
              </button>
            );
          })}
        </nav>
        <div className="sidebar-bottom">
          <div className="server-line">
            <Server size={16} />
            <span>Python FastAPI</span>
            <i className={health} />
          </div>
          <p>
            Mathematical calculations run on the server. The interface displays
            exact API results.
          </p>
          <a href="http://127.0.0.1:8000/docs" target="_blank" rel="noreferrer">
            API documentation <ArrowUpRight size={14} />
          </a>
        </div>
      </aside>
      <main className="main">
        <div className="topbar">
          <div className="breadcrumbs">
            <span>Logistic Map & Chaos</span>
            <ChevronRight size={15} />
            <b>{selected.title}</b>
          </div>
          <div className="top-right">
            <span className={`status ${health}`}>
              <span className="dot" />
              {health === 'online'
                ? 'Backend connected'
                : health === 'offline'
                  ? 'Backend offline'
                  : 'Checking backend'}
            </span>
            <span className="avatar">LM</span>
          </div>
        </div>
        <div className="content">
          {tab === 'overview' ? (
            <Overview />
          ) : tab === 'bifurcation' ? (
            <Bifurcation />
          ) : tab === 'cobweb' ? (
            <Cobweb />
          ) : tab === 'accuracy' ? (
            <Accuracy />
          ) : tab === 'lyapunov' ? (
            <LyapunovExplorer />
          ) : tab === 'butterfly' ? (
            <ButterflyExplorer />
          ) : tab === 'predictability' ? (
            <PredictabilityExplorer />
          ) : tab === 'population' ? (
            <PopulationExplorer />
          ) : tab === 'feigenbaum' ? (
            <FeigenbaumExplorer />
          ) : tab === 'control' ? (
            <ChaosControlExplorer />
          ) : (
            <Validation />
          )}
          <footer>
            <span>Logistic Map · Stability, Bifurcations & Chaos</span>
            <span>
              <CheckCircle2 size={14} /> Based on Python numerical models
            </span>
          </footer>
        </div>
      </main>
    </div>
  );
}