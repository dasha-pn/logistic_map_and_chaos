import type { SpectrumResult } from '../lib/chaosApi';

type Props = {
  data: SpectrumResult;
  selectedR: number;
  exponent: number | null;
  onSelect: (r: number) => void;
};

const W = 760;
const H = 395;

const LEFT = 60;
const RIGHT = 25;
const TOP = 25;
const BOTTOM = 45;

const Y_MIN = -2.5;
const Y_MAX = 0.8;

export default function LyapunovSpectrum({
  data,
  selectedR,
  exponent,
  onSelect,
}: Props) {
  const rMin = data.r_values[0];
  const rMax = data.r_values[data.r_values.length - 1];

  const plotWidth = W - LEFT - RIGHT;
  const plotHeight = H - TOP - BOTTOM;

  const X = (r: number) =>
    LEFT + ((r - rMin) / (rMax - rMin)) * plotWidth;

  const Y = (value: number) =>
    TOP + ((Y_MAX - value) / (Y_MAX - Y_MIN)) * plotHeight;

  const thresholds = [
    { r: 3, label: 'r₁' },
    { r: 1 + Math.sqrt(6), label: 'r₂' },
    { r: 3.54409036, label: 'r₃' },
    { r: 3.56994567, label: 'r∞' },
  ];

  const yTicks = [-2.5, -2, -1.5, -1, -0.5, 0, 0.5];

  return (
    <svg
      viewBox={`0 0 ${W} ${H}`}
      className="chart"
      role="img"
      aria-label="Lyapunov exponent spectrum"
    >
      <rect
        x={LEFT}
        y={TOP}
        width={plotWidth}
        height={plotHeight}
        fill="#111d30"
        stroke="#2a3c55"
      />

      {/* Horizontal grid */}

      {yTicks.map((value) => (
        <g key={value}>
          <line
            x1={LEFT}
            x2={W - RIGHT}
            y1={Y(value)}
            y2={Y(value)}
            stroke={value === 0 ? '#a1b5ca' : '#24344c'}
            strokeDasharray={value === 0 ? '6 5' : '3 7'}
          />

          <text
            x={LEFT - 10}
            y={Y(value) + 4}
            fill="#9cafc5"
            fontSize="12"
            textAnchor="end"
          >
            {value}
          </text>
        </g>
      ))}

      {/* Horizontal axis */}

      {Array.from({ length: 6 }, (_, i) => {
        const r = rMin + (i / 5) * (rMax - rMin);

        return (
          <g key={i}>
            <line
              x1={X(r)}
              x2={X(r)}
              y1={TOP}
              y2={H - BOTTOM}
              stroke="#24344c"
              strokeDasharray="3 7"
            />

            <text
              x={X(r)}
              y={H - BOTTOM + 20}
              textAnchor="middle"
              fill="#9cafc5"
              fontSize="12"
            >
              {r.toFixed(2)}
            </text>
          </g>
        );
      })}

      {/* Bifurcation thresholds */}

      {thresholds
        .filter((m) => m.r >= rMin && m.r <= rMax)
        .map((m) => (
          <g key={m.label}>
            <line
              x1={X(m.r)}
              x2={X(m.r)}
              y1={TOP}
              y2={H - BOTTOM}
              stroke="#f4b76b"
              strokeDasharray="4 5"
              opacity={0.65}
            />

            <text
              x={X(m.r) + 3}
              y={TOP + 14}
              fill="#f4b76b"
              fontSize="11"
            >
              {m.label}
            </text>
          </g>
        ))}

      {/* Lyapunov spectrum */}

      {data.r_values.map((r, i) => {
        const value = data.lyapunov_values[i];

        if (
          value === null ||
          !Number.isFinite(value) ||
          value < Y_MIN ||
          value > Y_MAX
        ) {
          return null;
        }

        return (
          <circle
            key={i}
            cx={X(r)}
            cy={Y(value)}
            r={1.7}
            fill={value > 0 ? '#f87171' : '#6fa6ff'}
            opacity={0.9}
          />
        );
      })}

      {/* Selected parameter */}

      <line
        x1={X(selectedR)}
        x2={X(selectedR)}
        y1={TOP}
        y2={H - BOTTOM}
        stroke="#65d6c1"
        strokeWidth={1.5}
        strokeDasharray="5 4"
      />

      {exponent !== null &&
        exponent >= Y_MIN &&
        exponent <= Y_MAX && (
          <circle
            cx={X(selectedR)}
            cy={Y(exponent)}
            r={5}
            fill="#65d6c1"
            stroke="#e2e8f0"
            strokeWidth={1.5}
          />
        )}

      {/* Clickable plot area */}

      <rect
        x={LEFT}
        y={TOP}
        width={plotWidth}
        height={plotHeight}
        fill="transparent"
        style={{ cursor: 'crosshair' }}
        onClick={(event) => {
          const svg = event.currentTarget.ownerSVGElement;
          const matrix = svg?.getScreenCTM();

          if (!svg || !matrix) return;

          const point = svg.createSVGPoint();
          point.x = event.clientX;
          point.y = event.clientY;

          const position = point.matrixTransform(
            matrix.inverse()
          );

          const ratio = Math.max(
            0,
            Math.min(1, (position.x - LEFT) / plotWidth)
          );

          onSelect(
            Number((rMin + ratio * (rMax - rMin)).toFixed(3))
          );
        }}
      />

      <text
        x={W / 2}
        y={H - 5}
        textAnchor="middle"
        fontSize="13"
        fill="#9cafc5"
      >
        Growth parameter r
      </text>

      <text x={15} y={17} fill="#9cafc5" fontSize="13">
        Lyapunov exponent λ
      </text>
    </svg>
  );
}