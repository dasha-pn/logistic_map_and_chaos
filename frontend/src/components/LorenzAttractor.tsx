import { useEffect, useMemo, useRef, useState } from 'react';

import {
  Activity,
  BookOpen,
  Info,
  Play,
  Pause,
  RefreshCw,
  RotateCcw,
  SlidersHorizontal,
} from 'lucide-react';

type Point3D = {
  x: number;
  y: number;
  z: number;
};

type Parameters = {
  sigma: number;
  rho: number;
  beta: number;
};

const DT = 0.005;
const TOTAL_STEPS = 16000;

const COLORS = {
  original: '#6fa6ff',
  perturbed: '#f4b76b',
  grid: '#24344c',
  text: '#9cafc5',
  background: '#0d1725',
};

// ============================================
// LORENZ SYSTEM
// ============================================

function derivative(point: Point3D, parameters: Parameters): Point3D {
  const { x, y, z } = point;
  const { sigma, rho, beta } = parameters;

  return {
    x: sigma * (y - x),
    y: x * (rho - z) - y,
    z: x * y - beta * z,
  };
}

function add(point: Point3D, increment: Point3D, scale: number): Point3D {
  return {
    x: point.x + scale * increment.x,
    y: point.y + scale * increment.y,
    z: point.z + scale * increment.z,
  };
}

// ============================================
// FOURTH-ORDER RUNGE-KUTTA METHOD
// ============================================

function rk4(point: Point3D, dt: number, parameters: Parameters): Point3D {
  const k1 = derivative(point, parameters);

  const k2 = derivative(add(point, k1, dt / 2), parameters);

  const k3 = derivative(add(point, k2, dt / 2), parameters);

  const k4 = derivative(add(point, k3, dt), parameters);

  return {
    x: point.x + (dt / 6) * (k1.x + 2 * k2.x + 2 * k3.x + k4.x),

    y: point.y + (dt / 6) * (k1.y + 2 * k2.y + 2 * k3.y + k4.y),

    z: point.z + (dt / 6) * (k1.z + 2 * k2.z + 2 * k3.z + k4.z),
  };
}

function generateTrajectory(
  initial: Point3D,
  parameters: Parameters,
): Point3D[] {
  const points: Point3D[] = [initial];

  let current = initial;

  for (let i = 0; i < TOTAL_STEPS; i++) {
    current = rk4(current, DT, parameters);

    if (
      !Number.isFinite(current.x) ||
      !Number.isFinite(current.y) ||
      !Number.isFinite(current.z)
    ) {
      break;
    }

    points.push(current);
  }

  return points;
}

function distance(a: Point3D, b: Point3D): number {
  return Math.hypot(a.x - b.x, a.y - b.y, a.z - b.z);
}

// ============================================
// PARAMETER CONTROL
// ============================================

type SliderProps = {
  label: string;
  value: number;
  min: number;
  max: number;
  step: number;
  onChange: (value: number) => void;
  format?: (value: number) => string;
};

function LorenzSlider({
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
        onChange={(event) => onChange(Number(event.target.value))}
      />

      <span className="range">
        <small>{min}</small>
        <small>{max}</small>
      </span>
    </label>
  );
}

// ============================================
// MAIN COMPONENT
// ============================================

export default function LorenzAttractor() {
  const canvasRef = useRef<HTMLCanvasElement>(null);

  const dragRef = useRef<{
    x: number;
    y: number;
  } | null>(null);

  const [sigma, setSigma] = useState(10);
  const [rho, setRho] = useState(28);
  const [beta, setBeta] = useState(8 / 3);

  const [precision, setPrecision] = useState(6);

  const [rotationX, setRotationX] = useState(0.15);
  const [rotationY, setRotationY] = useState(-0.25);

  const [zoom, setZoom] = useState(1);

  const [visible, setVisible] = useState(TOTAL_STEPS + 1);

  const [playing, setPlaying] = useState(false);
  const [autoRotate, setAutoRotate] = useState(false);

  const [showOriginal, setShowOriginal] = useState(true);

  const [showPerturbed, setShowPerturbed] = useState(true);

  const [speed, setSpeed] = useState(100);

  const epsilon = 10 ** -precision;

  // Calculate both trajectories independently.

  const trajectories = useMemo(() => {
    const parameters = {
      sigma,
      rho,
      beta,
    };

    return {
      original: generateTrajectory({ x: 1, y: 1, z: 1 }, parameters),

      perturbed: generateTrajectory({ x: 1 + epsilon, y: 1, z: 1 }, parameters),
    };
  }, [sigma, rho, beta, epsilon]);

  const total = Math.min(
    trajectories.original.length,
    trajectories.perturbed.length,
  );

  const currentIndex = Math.max(0, Math.min(visible - 1, total - 1));

  const currentDistance = distance(
    trajectories.original[currentIndex],
    trajectories.perturbed[currentIndex],
  );

  // ============================================
  // ANIMATION
  // ============================================

  useEffect(() => {
    setPlaying(false);
    setVisible(total);
  }, [trajectories, total]);

  useEffect(() => {
    if (!playing) return;

    const timer = window.setInterval(() => {
      setVisible((previous) => Math.min(previous + speed, total));
    }, 30);

    return () => window.clearInterval(timer);
  }, [playing, speed, total]);

  useEffect(() => {
    if (visible >= total) {
      setPlaying(false);
    }
  }, [visible, total]);

  useEffect(() => {
    if (!autoRotate) return;

    const timer = window.setInterval(() => {
      setRotationY((previous) => previous + 0.012);
    }, 30);

    return () => window.clearInterval(timer);
  }, [autoRotate]);

  // ============================================
  // CANVAS RENDERING
  // ============================================

  useEffect(() => {
    const canvas = canvasRef.current;

    if (!canvas) return;

    const ctx = canvas.getContext('2d');

    if (!ctx) return;

    const context: CanvasRenderingContext2D = ctx;

    const W = 1000;
    const H = 620;

    const ratio = window.devicePixelRatio || 1;

    canvas.width = W * ratio;
    canvas.height = H * ratio;

    context.scale(ratio, ratio);

    context.fillStyle = COLORS.background;
    context.fillRect(0, 0, W, H);

    const centerX = W / 2;
    const centerY = H / 2;

    // Determine a common 3D bounding box.

    let minX = Infinity;
    let maxX = -Infinity;

    let minY = Infinity;
    let maxY = -Infinity;

    let minZ = Infinity;
    let maxZ = -Infinity;

    for (const points of [trajectories.original, trajectories.perturbed]) {
      for (const point of points) {
        minX = Math.min(minX, point.x);
        maxX = Math.max(maxX, point.x);

        minY = Math.min(minY, point.y);
        maxY = Math.max(maxY, point.y);

        minZ = Math.min(minZ, point.z);
        maxZ = Math.max(maxZ, point.z);
      }
    }

    const offsetX = (minX + maxX) / 2;
    const offsetY = (minY + maxY) / 2;
    const offsetZ = (minZ + maxZ) / 2;

    const extent = Math.max(maxX - minX, maxY - minY, maxZ - minZ, 1);

    const scale = (Math.min(W, H) * 0.8 * zoom) / extent;

    // Orthographic projection of rotated 3D points.

    function project(point: Point3D) {
      const x = point.x - offsetX;
      const y = point.y - offsetY;
      const z = point.z - offsetZ;

      const rotatedX = x * Math.cos(rotationY) - y * Math.sin(rotationY);

      const rotatedY = x * Math.sin(rotationY) + y * Math.cos(rotationY);

      const rotatedZ = z * Math.cos(rotationX) - rotatedY * Math.sin(rotationX);

      return {
        x: centerX + rotatedX * scale,
        y: centerY - rotatedZ * scale,
      };
    }

    // Background grid.

    context.strokeStyle = COLORS.grid;
    context.lineWidth = 1;
    context.globalAlpha = 0.35;

    for (let x = 0; x <= W; x += 50) {
      context.beginPath();
      context.moveTo(x, 0);
      context.lineTo(x, H);
      context.stroke();
    }

    for (let y = 0; y <= H; y += 50) {
      context.beginPath();
      context.moveTo(0, y);
      context.lineTo(W, y);
      context.stroke();
    }

    context.globalAlpha = 1;

    // Draw the trajectory and its current position.

    function drawTrajectory(points: Point3D[], color: string) {
      const limit = Math.min(visible, points.length);

      if (limit < 1) return;

      context.beginPath();

      for (let i = 0; i < limit; i++) {
        const point = project(points[i]);

        if (i === 0) {
          context.moveTo(point.x, point.y);
        } else {
          context.lineTo(point.x, point.y);
        }
      }

      context.strokeStyle = color;
      context.lineWidth = 1.15;
      context.globalAlpha = 0.65;

      context.shadowColor = color;
      context.shadowBlur = 2;

      context.stroke();

      context.shadowBlur = 0;
      context.globalAlpha = 1;

      const last = project(points[limit - 1]);

      context.beginPath();

      context.arc(last.x, last.y, 4.5, 0, Math.PI * 2);

      context.fillStyle = color;

      context.shadowColor = color;
      context.shadowBlur = 16;

      context.fill();

      context.shadowBlur = 0;
    }

    if (showOriginal) {
      drawTrajectory(trajectories.original, COLORS.original);
    }

    if (showPerturbed) {
      drawTrajectory(trajectories.perturbed, COLORS.perturbed);
    }

    // Plot information.

    context.fillStyle = COLORS.text;
    context.font = '13px system-ui';

    context.fillText('LORENZ SYSTEM · 3D PROJECTION', 24, 28);

    context.fillStyle = '#65d6c1';

    context.fillText(`t = ${(currentIndex * DT).toFixed(2)}`, 24, 50);

    context.fillStyle = COLORS.text;

    context.fillText('Drag to rotate the attractor', 24, H - 24);

    // Orientation axes.

    const origin = {
      x: W - 85,
      y: H - 85,
    };

    const axes = [
      {
        label: 'x',
        color: '#f87171',
        point: { x: 1, y: 0, z: 0 },
      },
      {
        label: 'y',
        color: '#65d6c1',
        point: { x: 0, y: 1, z: 0 },
      },
      {
        label: 'z',
        color: '#6fa6ff',
        point: { x: 0, y: 0, z: 1 },
      },
    ];

    const base = project({
      x: 0,
      y: 0,
      z: 0,
    });

    for (const axis of axes) {
      const p = project(axis.point);

      const endX = origin.x + ((p.x - base.x) / scale) * 45;

      const endY = origin.y + ((p.y - base.y) / scale) * 45;

      context.beginPath();

      context.moveTo(origin.x, origin.y);
      context.lineTo(endX, endY);

      context.strokeStyle = axis.color;
      context.lineWidth = 2;

      context.stroke();

      context.fillStyle = axis.color;

      context.fillText(axis.label, endX + 5, endY - 5);
    }
  }, [
    trajectories,
    visible,
    currentIndex,
    rotationX,
    rotationY,
    zoom,
    showOriginal,
    showPerturbed,
  ]);

  // ============================================
  // CONTROL ACTIONS
  // ============================================

  function resetView() {
    setRotationX(0.15);
    setRotationY(-0.25);
    setZoom(1);
    setAutoRotate(false);
  }

  function resetParameters() {
    setSigma(10);
    setRho(28);
    setBeta(8 / 3);
    setPrecision(6);
    setPlaying(false);
    setVisible(total);
    setShowOriginal(true);
    setShowPerturbed(true);
    resetView();
  }

  // ============================================
  // USER INTERFACE
  // ============================================

  return (
    <>
      <section className="panel">
        <div className="panel-title">
          <div>
            <span className="eyebrow">CONTINUOUS DYNAMICAL SYSTEMS</span>

            <h2>Lorenz Attractor</h2>

            <p className="muted">
              A classical geometric representation of deterministic chaos.
            </p>
          </div>

          <Activity size={22} />
        </div>

        <div className="notice">
          <Info size={16} />

          <span>
            Unlike the discrete logistic map, the Lorenz system is a
            three-dimensional continuous dynamical system. The two systems
            illustrate the same phenomenon: sensitivity to initial conditions.
          </span>
        </div>
      </section>

      <div className="plot-layout">
        {/* Controls */}

        <section className="panel control-panel">
          <div className="panel-title">
            <h2>Lorenz parameters</h2>
            <SlidersHorizontal size={18} />
          </div>

          <LorenzSlider
            label="Sigma σ"
            value={sigma}
            min={1}
            max={25}
            step={0.5}
            onChange={setSigma}
            format={(value) => value.toFixed(1)}
          />

          <LorenzSlider
            label="Rho ρ"
            value={rho}
            min={0}
            max={50}
            step={0.5}
            onChange={setRho}
            format={(value) => value.toFixed(1)}
          />

          <LorenzSlider
            label="Beta β"
            value={beta}
            min={0.5}
            max={5}
            step={0.01}
            onChange={setBeta}
            format={(value) => value.toFixed(3)}
          />

          <LorenzSlider
            label="Initial precision p"
            value={precision}
            min={3}
            max={10}
            step={1}
            onChange={setPrecision}
          />

          <div className="metric">
            <span>Initial perturbation ε₀</span>

            <strong>{epsilon.toExponential(0)}</strong>

            <small>Applied to the initial x-coordinate</small>
          </div>

          <div className="divider" />

          <p className="hint-title">Explore system behavior</p>

          <div className="preset-row">
            <button
              className="chip"
              onClick={() => {
                setSigma(10);
                setRho(0.5);
                setBeta(8 / 3);
              }}
            >
              Stable origin
            </button>

            <button
              className="chip"
              onClick={() => {
                setSigma(10);
                setRho(15);
                setBeta(8 / 3);
              }}
            >
              Stable equilibria
            </button>

            <button
              className="chip"
              onClick={() => {
                setSigma(10);
                setRho(28);
                setBeta(8 / 3);
              }}
            >
              Classical chaos
            </button>
          </div>

          <div className="divider" />

          <LorenzSlider
            label="Zoom"
            value={zoom}
            min={0.5}
            max={2}
            step={0.05}
            onChange={setZoom}
            format={(value) => `${value.toFixed(2)}×`}
          />

          <LorenzSlider
            label="Horizontal rotation"
            value={rotationY}
            min={-6.28}
            max={6.28}
            step={0.01}
            onChange={(value) => {
              setAutoRotate(false);
              setRotationY(value);
            }}
            format={(value) => value.toFixed(2)}
          />

          <LorenzSlider
            label="Vertical rotation"
            value={rotationX}
            min={-1.57}
            max={1.57}
            step={0.01}
            onChange={setRotationX}
            format={(value) => value.toFixed(2)}
          />

          <LorenzSlider
            label="Animation speed"
            value={speed}
            min={20}
            max={300}
            step={20}
            onChange={setSpeed}
          />

          <div className="button-row">
            <button
              className="primary"
              onClick={() => {
                if (visible >= total) {
                  setVisible(1);
                }

                setPlaying((previous) => !previous);
              }}
            >
              {playing ? <Pause size={16} /> : <Play size={16} />}

              {playing ? 'Pause' : 'Play'}
            </button>

            <button
              className="secondary"
              onClick={() => {
                setPlaying(false);
                setVisible(1);
              }}
            >
              <RefreshCw size={16} />
              Restart
            </button>
          </div>

          <div className="preset-row">
            <button
              className={autoRotate ? 'chip selected' : 'chip'}
              aria-pressed={autoRotate}
              onClick={() => setAutoRotate((previous) => !previous)}
            >
              {autoRotate ? 'Stop rotation' : 'Auto rotate'}
            </button>

            <button
              className="chip"
              onClick={() => {
                setPlaying(false);
                setVisible(total);
              }}
            >
              Show full attractor
            </button>
          </div>

          <div className="divider" />

          <button className="secondary" onClick={resetView}>
            <RotateCcw size={16} />
            Reset view
          </button>

          <button className="secondary" onClick={resetParameters}>
            <RefreshCw size={16} />
            Reset parameters
          </button>
        </section>

        {/* Main three-dimensional visualization */}

        <section className="panel plot-panel">
          <div className="panel-title">
            <div>
              <h2>The butterfly attractor</h2>

              <small>RK4 integration · dt = {DT}</small>
            </div>

            <span className="tag">3D projection</span>
          </div>

          <div
            style={{
              background: COLORS.background,
              border: '1px solid #2a3c55',
              borderRadius: '12px',
              overflow: 'hidden',
            }}
          >
            <canvas
              ref={canvasRef}
              role="img"
              aria-label="Three-dimensional projection of two Lorenz system trajectories"
              style={{
                width: '100%',
                display: 'block',
                cursor: 'grab',
                touchAction: 'none',
              }}
              onPointerDown={(event) => {
                event.currentTarget.setPointerCapture(event.pointerId);

                dragRef.current = {
                  x: event.clientX,
                  y: event.clientY,
                };

                setAutoRotate(false);
              }}
              onPointerMove={(event) => {
                if (!dragRef.current) return;

                const dx = event.clientX - dragRef.current.x;

                const dy = event.clientY - dragRef.current.y;

                setRotationY((previous) => {
                  const angle = previous + dx * 0.008;

                  return Math.atan2(Math.sin(angle), Math.cos(angle));
                });

                setRotationX((previous) =>
                  Math.max(-1.57, Math.min(1.57, previous + dy * 0.008)),
                );

                dragRef.current = {
                  x: event.clientX,
                  y: event.clientY,
                };
              }}
              onPointerUp={() => {
                dragRef.current = null;
              }}
              onPointerCancel={() => {
                dragRef.current = null;
              }}
              onLostPointerCapture={() => {
                dragRef.current = null;
              }}
            />
          </div>

          <div className="chart-footer">
            <span style={{ color: COLORS.original }}>
              ━ Original trajectory
            </span>

            <span style={{ color: COLORS.perturbed }}>
              ━ Perturbed trajectory
            </span>
          </div>

          <div className="preset-row">
            <button
              className={showOriginal ? 'chip selected' : 'chip'}
              aria-pressed={showOriginal}
              onClick={() => setShowOriginal((previous) => !previous)}
            >
              {showOriginal ? 'Hide' : 'Show'} original
            </button>

            <button
              className={showPerturbed ? 'chip selected' : 'chip'}
              aria-pressed={showPerturbed}
              onClick={() => setShowPerturbed((previous) => !previous)}
            >
              {showPerturbed ? 'Hide' : 'Show'} perturbed
            </button>
          </div>

          <div className="divider" />

          <LorenzSlider
            label="Simulation time"
            value={currentIndex}
            min={0}
            max={total - 1}
            step={1}
            onChange={(value) => {
              setPlaying(false);
              setVisible(value + 1);
            }}
            format={(value) => (value * DT).toFixed(2)}
          />

          <div className="metric-grid">
            <div className="metric">
              <span>Simulated time</span>

              <strong>{(currentIndex * DT).toFixed(2)}</strong>

              <small>Time units</small>
            </div>

            <div className="metric">
              <span>Current trajectory separation</span>

              <strong>{currentDistance.toExponential(3)}</strong>

              <small>Euclidean distance</small>
            </div>
          </div>

          <p className="muted">
            Drag the plot to change the viewing angle, or enable automatic
            rotation. Play the simulation to observe how the two initially close
            trajectories evolve independently.
          </p>
        </section>
      </div>

      {/* Mathematical foundations */}

      <section className="panel">
        <div className="panel-title">
          <h2>Mathematical foundations</h2>
          <BookOpen size={18} />
        </div>

        <div className="layout-2">
          <div>
            <h3>The Lorenz equations</h3>

            <div className="formula">dx/dt = σ(y − x)</div>

            <div className="formula">dy/dt = x(ρ − z) − y</div>

            <div className="formula">dz/dt = xy − βz</div>

            <p className="muted">
              A system of three coupled nonlinear ordinary differential
              equations.
            </p>
          </div>

          <div>
            <h3>Initial conditions</h3>

            <div className="formula">u₀ = (1, 1, 1)</div>

            <div className="formula">ũ₀ = (1 + ε₀, 1, 1)</div>

            <p>
              Both trajectories are computed using the same equations and
              parameters. Their initial states differ only in the first
              coordinate.
            </p>
          </div>
        </div>

        <div className="divider" />

        <h3>Numerical integration</h3>

        <p>
          The trajectories are approximated using the fourth-order Runge–Kutta
          method:
        </p>

        <div className="formula">k₁ = F(uₙ)</div>

        <div className="formula">k₂ = F(uₙ + hk₁/2)</div>

        <div className="formula">k₃ = F(uₙ + hk₂/2)</div>

        <div className="formula">k₄ = F(uₙ + hk₃)</div>

        <div className="formula">uₙ₊₁ = uₙ + h(k₁ + 2k₂ + 2k₃ + k₄)/6</div>

        <p className="muted">
          Under suitable smoothness assumptions, RK4 has a local truncation
          error of O(h⁵) and a global discretization error of O(h⁴) over a fixed
          finite time interval. Long-term chaotic trajectories remain sensitive
          to numerical errors.
        </p>

        <div className="divider" />

        <h3>Trajectory separation</h3>

        <div className="formula">d(t) = √(Δx² + Δy² + Δz²)</div>

        <p>
          In chaotic regimes, nearby trajectories can separate substantially
          even though both are generated by a deterministic system.
        </p>

        <div className="notice">
          <Info size={15} />

          <span>
            This visualization is a supplementary continuous-system
            demonstration computed locally in the browser. It does not replace
            the logistic map experiments, and a finite numerical trajectory
            alone is not a rigorous proof of chaos.
          </span>
        </div>
      </section>
    </>
  );
}
