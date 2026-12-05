import { useState } from 'react';

import {
  Activity,
  BookOpen,
  Info,
  SlidersHorizontal,
} from 'lucide-react';

import { chaosApi } from './lib/chaosApi';
import { useRemote } from './lib/hooks';
import LyapunovSpectrum from './components/LyapunovSpectrum';

export default function LyapunovExplorer() {
  const [r, setR] = useState(3.9);
  const [x0, setX0] = useState(0.3);

  const exponent = useRemote(
    (signal) =>
      chaosApi.lyapunov(r, x0, 10000, 1000, signal),
    [r, x0]
  );

  const spectrum = useRemote(
    (signal) =>
      chaosApi.spectrum(
        2.5,
        4,
        1000,
        x0,
        2000,
        1000,
        signal
      ),
    [x0]
  );

  const data = exponent.loading || exponent.error
    ? undefined
    : exponent.data;

  const lambda = data?.lyapunov_exponent;

  const lambdaText = data?.critical_derivative_encountered
    ? '−∞'
    : lambda == null
      ? '—'
      : lambda.toFixed(6);

  const regime =
    lambda == null
      ? data?.critical_derivative_encountered
        ? 'Critical derivative'
        : '—'
      : Math.abs(lambda) < 0.001
        ? 'Near critical'
        : lambda > 0
          ? 'Expanding'
          : 'Contracting';

  const error = exponent.error || spectrum.error;
  const loading = exponent.loading || spectrum.loading;

  return (
    <>
      <header className="section-head">
        <div>
          <span className="eyebrow">
            CHAOS & SENSITIVITY
          </span>

          <h1>Lyapunov Explorer</h1>

          <p>
            Investigate how infinitesimal perturbations
            grow or decay in the logistic map.
          </p>
        </div>

        <div className="formula">
          λ = lim (1/N) Σ ln |f′(xₙ)|
        </div>
      </header>

      {error && (
        <div className="error">
          API request failed: {error}
        </div>
      )}

      {loading && (
        <span className="loading">
          Updating mathematical results…
        </span>
      )}

      <div className="plot-layout">

        {/* Controls */}

        <section className="panel control-panel">
          <div className="panel-title">
            <h2>Model parameters</h2>
            <SlidersHorizontal size={18} />
          </div>

          <label className="slider-row">
            <span>
              <b>Growth parameter r</b>
              <strong>{r.toFixed(3)}</strong>
            </span>

            <input
              type="range"
              min={2.5}
              max={4}
              step={0.001}
              value={r}
              onChange={(e) => setR(Number(e.target.value))}
            />

            <span className="range">
              <small>2.5</small>
              <small>4.0</small>
            </span>
          </label>

          <label className="slider-row">
            <span>
              <b>Initial state x₀</b>
              <strong>{x0.toFixed(3)}</strong>
            </span>

            <input
              type="range"
              min={0.01}
              max={0.99}
              step={0.01}
              value={x0}
              onChange={(e) => setX0(Number(e.target.value))}
            />

            <span className="range">
              <small>0.01</small>
              <small>0.99</small>
            </span>
          </label>

          <div className="divider" />

          <p className="hint-title">
            Explore dynamic regimes
          </p>

          <div className="preset-row">
            {[
              { r: 2.5, label: 'Fixed point' },
              { r: 3, label: 'Critical' },
              { r: 3.2, label: 'Period 2' },
              { r: 3.5, label: 'Period 4' },
              { r: 3.83, label: 'Period 3' },
              { r: 3.9, label: 'Chaos' },
              { r: 4, label: 'Fully chaotic' },
            ].map((preset) => (
              <button
                key={preset.r}
                className={
                  r === preset.r
                    ? 'chip selected'
                    : 'chip'
                }
                onClick={() => setR(preset.r)}
              >
                {preset.label}
              </button>
            ))}
          </div>

          <div className="divider" />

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
              {lambdaText}
            </strong>
            <small>{regime}</small>
          </div>

          <p className="muted">
            {data?.classification ?? 'Awaiting results'}
          </p>

          <div className="notice">
            <Info size={15} />
            <span>
              All numerical results are calculated
              by the Python backend.
            </span>
          </div>
        </section>

        {/* Spectrum plot */}

        <section className="panel plot-panel">
          <div className="panel-title">
            <div>
              <h2>Lyapunov spectrum</h2>

              <small>
                {spectrum.data?.r_values.length ?? 0}
                {' '}parameter samples
              </small>
            </div>

            <Activity size={18} />
          </div>

          {spectrum.data &&
            !spectrum.loading &&
            !spectrum.error && (
              <LyapunovSpectrum
                data={spectrum.data}
                selectedR={r}
                exponent={lambda ?? null}
                onSelect={setR}
              />
            )}

          <div className="chart-footer">
            <span style={{ color: '#6fa6ff' }}>
              ● λ ≤ 0
            </span>

            <span style={{ color: '#f87171' }}>
              ● λ &gt; 0
            </span>

            <span style={{ color: '#65d6c1' }}>
              ● Selected parameter
            </span>
          </div>

          <p className="muted">
            Click the spectrum or move the slider to
            investigate the selected parameter. Values
            outside the displayed vertical range and
            negative infinity are omitted from the plot.
          </p>
        </section>
      </div>

      {/* Mathematical interpretation */}

      <div className="callouts">
        <div>
          <h3 style={{ color: '#6fa6ff' }}>
            λ &lt; 0
          </h3>

          <strong>Contraction</strong>

          <p>
            Infinitesimal perturbations decay
            exponentially on average.
          </p>
        </div>

        <div>
          <h3 style={{ color: '#f4b76b' }}>
            λ ≈ 0
          </h3>

          <strong>Critical dynamics</strong>

          <p>
            First-order exponential stability
            analysis may be inconclusive.
          </p>
        </div>

        <div>
          <h3 style={{ color: '#f87171' }}>
            λ &gt; 0
          </h3>

          <strong>Sensitivity</strong>

          <p>
            Infinitesimal perturbations expand on
            average, indicating possible chaos.
          </p>
        </div>
      </div>

      {/* Mathematical validation */}

      <section className="panel">
        <div className="panel-title">
          <h2>Mathematical foundations</h2>
          <BookOpen size={18} />
        </div>

        <p>
          The derivative of the logistic map is:
        </p>

        <div className="formula">
          f′(xₙ) = r(1 − 2xₙ)
        </div>

        <p>
          The Lyapunov exponent measures the average
          logarithmic rate of infinitesimal perturbation
          growth along a trajectory.
        </p>

        <div className="formula">
          λₙ = (1/N) Σ ln |r(1 − 2xₙ)|
        </div>

        <p>
          At r = 4, the exact asymptotic exponent
          is ln 2 for almost every initial condition.
        </p>

        <div className="metric-grid">
          <div className="metric">
            <span>Exact value at r = 4</span>
            <strong>{Math.log(2).toFixed(6)}</strong>
            <small>Analytical result</small>
          </div>

          {r === 4 && lambda != null && (
            <div className="metric">
              <span>Absolute numerical error</span>
              <strong>
                {Math.abs(lambda - Math.log(2))
                  .toExponential(3)}
              </strong>
              <small>Compared with ln 2</small>
            </div>
          )}
        </div>
      </section>
    </>
  );
}