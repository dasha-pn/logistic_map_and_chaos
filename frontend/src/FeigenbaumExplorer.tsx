import { useState } from 'react';
import {
  BookOpen,
  GitBranch,
  Info,
  SlidersHorizontal,
  TriangleAlert,
} from 'lucide-react';
import { api } from './lib/api';
import { useRemote } from './lib/hooks';
import ChaosLineChart from './components/ChaosLineChart';

export default function FeigenbaumExplorer() {
  const [maxDoublings, setMaxDoublings] = useState(6);
  const [maxSuperstableK, setMaxSuperstableK] = useState(8);

  const cascade = useRemote(
    async (signal) => {
      const [bifurcation, superstable] = await Promise.all([
        api.feigenbaumBifurcation(maxDoublings, signal),
        api.feigenbaumSuperstable(maxSuperstableK, signal),
      ]);
      return { bifurcation, superstable };
    },
    [maxDoublings, maxSuperstableK],
  );

  const data = cascade.loading || cascade.error ? undefined : cascade.data;
  const bif = data?.bifurcation;
  const sup = data?.superstable;

  const refDelta = bif?.reference_delta ?? 4.669201609102991;
  const refRInf = bif?.reference_r_infinity ?? 3.569945671870945;

  const bifRatios = bif?.ratios ?? [];
  const supRatios = sup?.ratios ?? [];

  const maxKPlot = Math.max(
    2,
    ...bifRatios.map((r) => r.k),
    ...supRatios.map((r) => r.k),
  );

  const ratioSeries = [
    {
      label: 'Universal Feigenbaum δ',
      color: '#f4b76b',
      dashed: true,
      points: [
        { x: 1, y: refDelta },
        { x: maxKPlot, y: refDelta },
      ],
    },
    {
      label: 'Bifurcation ratios δₖ (from rₖ)',
      color: '#6fa6ff',
      points: bifRatios.map((r) => ({ x: r.k, y: r.delta_k })),
    },
    {
      label: 'Superstable ratios δ̃ₖ (from r̃ₖ)',
      color: '#65d6c1',
      points: supRatios.map((r) => ({ x: r.k, y: r.delta_k })),
    },
  ];

  const allRatioValues = [
    refDelta,
    ...bifRatios.map((r) => r.delta_k),
    ...supRatios.map((r) => r.delta_k),
  ].filter(Number.isFinite);
  const yRatioMin = Math.floor((Math.min(...allRatioValues) - 0.1) * 10) / 10;
  const yRatioMax = Math.ceil((Math.max(...allRatioValues) + 0.1) * 10) / 10;

  const errorSeries = [
    {
      label: '|δₖ − δ| (bifurcation)',
      color: '#6fa6ff',
      points: bifRatios.map((r) => ({
        x: r.k,
        y: r.absolute_error > 0 ? r.absolute_error : NaN,
      })),
    },
    {
      label: '|δ̃ₖ − δ| (superstable)',
      color: '#65d6c1',
      points: supRatios.map((r) => ({
        x: r.k,
        y: r.absolute_error > 0 ? r.absolute_error : NaN,
      })),
    },
    {
      label: 'float64 cancellation bound',
      color: '#f87171',
      dashed: true,
      points: supRatios.map((r) => ({
        x: r.k,
        y: r.float64_roundoff_bound > 0 ? r.float64_roundoff_bound : NaN,
      })),
    },
  ];

  const errValues = errorSeries
    .flatMap((s) => s.points.map((p) => p.y))
    .filter((v) => Number.isFinite(v) && v > 0);
  const logErrMin = errValues.length
    ? Math.floor(Math.min(-10, ...errValues.map((v) => Math.log10(v))))
    : -10;
  const logErrMax = errValues.length
    ? Math.ceil(Math.max(0, ...errValues.map((v) => Math.log10(v))))
    : 0;

  const bestSupRatio = supRatios.length
    ? supRatios.reduce((best, cur) =>
        cur.absolute_error < best.absolute_error ? cur : best,
      )
    : null;

  return (
    <>
      <header className="section-head">
        <div>
          <span className="eyebrow">UNIVERSALITY & RENORMALIZATION</span>
          <h1>Feigenbaum Universality</h1>
          <p>
            Measure the geometric scaling rate of period-doubling cascades and
            explore floating-point precision limits.
          </p>
        </div>
        <div className="formula">
          δ = lim (r<sub>k</sub> − r<sub>k−1</sub>) / (r<sub>k+1</sub> − r
          <sub>k</sub>) ≈ 4.6692
        </div>
      </header>

      {cascade.error && (
        <div className="error">
          <TriangleAlert size={16} />
          <div>
            API request failed: {cascade.error}
            <p>Check the parameters and make sure FastAPI is running.</p>
          </div>
        </div>
      )}

      {cascade.loading && (
        <span className="loading">
          Solving period-doubling and superstable cascades…
        </span>
      )}

      <div className="plot-layout">
        <section className="panel control-panel">
          <div className="panel-title">
            <h2>Cascade depth</h2>
            <SlidersHorizontal size={18} />
          </div>

          <label className="slider-row">
            <span>
              <b>Bifurcation doublings k_max</b>
              <strong>
                {maxDoublings} (period 2^{maxDoublings + 1})
              </strong>
            </span>
            <input
              type="range"
              min={3}
              max={7}
              step={1}
              value={maxDoublings}
              onChange={(e) => setMaxDoublings(Number(e.target.value))}
            />
            <span className="range">
              <small>3</small>
              <small>7</small>
            </span>
          </label>

          <label className="slider-row">
            <span>
              <b>Superstable order k_max</b>
              <strong>
                {maxSuperstableK} (period 2^{maxSuperstableK})
              </strong>
            </span>
            <input
              type="range"
              min={4}
              max={9}
              step={1}
              value={maxSuperstableK}
              onChange={(e) => setMaxSuperstableK(Number(e.target.value))}
            />
            <span className="range">
              <small>4</small>
              <small>9</small>
            </span>
          </label>

          <div className="divider" />

          <div className="metric">
            <span>Best superstable estimate</span>
            <strong style={{ color: '#65d6c1' }}>
              {bestSupRatio ? bestSupRatio.delta_k.toFixed(6) : '—'}
            </strong>
            <small>
              {bestSupRatio
                ? `At k = ${bestSupRatio.k} (error ${bestSupRatio.relative_error_percent.toFixed(4)}%)`
                : 'Awaiting calculation'}
            </small>
          </div>

          <div className="notice">
            <Info size={15} />
            <span>
              Superstable cycles satisfy f<sub>r</sub>
              <sup>2ᵏ</sup>(1/2) = 1/2. Because this is a scalar equation without
              multiplier derivatives, it resolves higher doublings in float64
              than direct bifurcation root-finding.
            </span>
          </div>
        </section>

        <section className="panel plot-panel">
          <div className="panel-title">
            <div>
              <h2>Convergence of scaling ratios δₖ</h2>
              <small>Bifurcation thresholds vs. superstable cycles</small>
            </div>
            <GitBranch size={18} />
          </div>

          {data && (
            <ChaosLineChart
              series={ratioSeries}
              xMin={1}
              xMax={maxKPlot}
              yMin={yRatioMin}
              yMax={yRatioMax}
              xLabel="Doubling index k"
              yLabel="Estimated ratio δₖ"
            />
          )}

          <p className="muted">
            Both sequences converge geometrically to the same universal constant
            δ ≈ 4.6692016091, independent of whether bifurcation or superstable
            points are tracked.
          </p>
        </section>
      </div>

      <div className="callouts">
        <div>
          <h3>Universal constant δ</h3>
          <strong>{refDelta.toFixed(9)}</strong>
          <p>Feigenbaum parameter-scaling constant for quadratic maps.</p>
        </div>

        <div>
          <h3>Accumulation point r∞</h3>
          <strong>{refRInf.toFixed(9)}</strong>
          <p>Onset of chaos at the limit of the period-doubling cascade.</p>
        </div>

        <div>
          <h3>Extrapolated r∞</h3>
          <strong style={{ color: '#65d6c1' }}>
            {bifRatios.length
              ? bifRatios[bifRatios.length - 1].estimated_r_infinity.toFixed(8)
              : '—'}
          </strong>
          <p>Geometric series estimate r_k + Δr_k / (δ − 1).</p>
        </div>
      </div>

      {/* Floating-point error analysis */}
      <section className="panel">
        <div className="panel-title">
          <div>
            <h2>Asymptotic error vs. float64 cancellation</h2>
            <small>
              Why numerical estimates of δₖ degrade at high doubling orders
            </small>
          </div>
          <span className="tag">Logarithmic scale</span>
        </div>

        {data && errValues.length > 0 && (
          <ChaosLineChart
            series={errorSeries}
            xMin={1}
            xMax={maxKPlot}
            yMin={logErrMin}
            yMax={logErrMax}
            logScale
            xLabel="Doubling index k"
            yLabel="Absolute error |δₖ − δ|"
          />
        )}

        <div className="notice">
          <Info size={15} />
          <span>
            As interval widths Δr̃ₖ shrink by a factor of ~4.67 per step,
            subtracting nearby float64 numbers loses significant digits at rate
            ~ε_mach / Δr̃ₖ.
          </span>
        </div>
      </section>

      {/* Bifurcation & Superstable tables */}
      <div className="layout-2">
        <section className="panel">
          <div className="panel-title">
            <h2>Bifurcation thresholds rₖ</h2>
            <span className="tag">f^p(x)=x, (f^p)'(x)=−1</span>
          </div>
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>k</th>
                  <th>Period</th>
                  <th>Threshold rₖ</th>
                  <th>Source</th>
                </tr>
              </thead>
              <tbody>
                {bif?.thresholds.map((row) => (
                  <tr key={row.k}>
                    <td>{row.k}</td>
                    <td>
                      {row.period_losing_stability} → {row.period_emerging}
                    </td>
                    <td>{row.r.toFixed(10)}</td>
                    <td>{row.source}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>

        <section className="panel">
          <div className="panel-title">
            <h2>Superstable ratios δ̃ₖ</h2>
            <span className="tag">f^(2^k)(0.5) = 0.5</span>
          </div>
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>k</th>
                  <th>Ratio δ̃ₖ</th>
                  <th>|δ̃ₖ − δ|</th>
                  <th>Interval Δr̃ₖ</th>
                </tr>
              </thead>
              <tbody>
                {supRatios.map((row) => (
                  <tr key={row.k}>
                    <td>{row.k}</td>
                    <td>{row.delta_k.toFixed(6)}</td>
                    <td>{row.absolute_error.toExponential(2)}</td>
                    <td>{row.interval_width.toExponential(2)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>
      </div>

      {/* Mathematical foundations */}
      <section className="panel">
        <div className="panel-title">
          <h2>Mathematical foundations</h2>
          <BookOpen size={18} />
        </div>

        <p>
          For any smooth unimodal map with a nondegenerate quadratic maximum (f
          ''(x<sub>c</sub>) ≠ 0), successive period-doubling
          bifurcations accumulate geometrically:
        </p>

        <div className="formula">
          r<sub>∞</sub> − r<sub>k</sub> ∼ C · δ<sup>−k</sup>,   δ =
          4.669201609102990...
        </div>

        <p className="muted">
          Because the scaling constant δ depends only on the quadratic order of
          the critical point, the logistic map shares the exact same bifurcation
          ratios as the sine map and physical convective/electronic systems
          undergoing period doubling.
        </p>
      </section>
    </>
  );
}