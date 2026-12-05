type Point = {
  x: number;
  y: number;
};

type Series = {
  label: string;
  color: string;
  points: Point[];
  dashed?: boolean;
};

type Props = {
  series: Series[];
  xMin: number;
  xMax: number;
  yMin: number;
  yMax: number;
  xLabel?: string;
  yLabel?: string;
  logScale?: boolean;
  threshold?: number;
  crossing?: number | null;
};

const W = 760;
const H = 395;

const LEFT = 65;
const RIGHT = 25;
const TOP = 30;
const BOTTOM = 45;

export default function ChaosLineChart({
  series,
  xMin,
  xMax,
  yMin,
  yMax,
  xLabel = 'Iteration n',
  yLabel = 'Value',
  logScale = false,
  threshold,
  crossing,
}: Props) {
  const width = W - LEFT - RIGHT;
  const height = H - TOP - BOTTOM;

  const X = (x: number) => LEFT + ((x - xMin) / (xMax - xMin)) * width;

  const transform = (y: number) => (logScale ? Math.log10(y) : y);

  const Y = (y: number) => TOP + ((yMax - y) / (yMax - yMin)) * height;

  const makePath = (points: Point[]) => {
    let path = '';
    let started = false;

    for (const point of points) {
      const value = transform(point.y);

      if (
        !Number.isFinite(point.x) ||
        !Number.isFinite(value) ||
        point.x < xMin ||
        point.x > xMax ||
        value < yMin ||
        value > yMax
      ) {
        started = false;
        continue;
      }

      path += `${started ? 'L' : 'M'} 
          ${X(point.x).toFixed(2)} 
          ${Y(value).toFixed(2)} `;

      started = true;
    }

    return path;
  };

  const thresholdValue =
    threshold === undefined ? undefined : transform(threshold);

  return (
    <>
      <svg
        viewBox={`0 0 ${W} ${H}`}
        className="chart"
        role="img"
        aria-label={`${yLabel} against ${xLabel}`}
      >
        <rect
          x={LEFT}
          y={TOP}
          width={width}
          height={height}
          fill="#111d30"
          stroke="#2a3c55"
        />

        {/* Horizontal grid */}

        {Array.from({ length: 5 }, (_, i) => {
          const value = yMin + (i / 4) * (yMax - yMin);

          return (
            <g key={`y-${i}`}>
              <line
                x1={LEFT}
                x2={W - RIGHT}
                y1={Y(value)}
                y2={Y(value)}
                stroke="#24344c"
                strokeDasharray="3 7"
              />

              <text
                x={LEFT - 10}
                y={Y(value) + 4}
                fill="#9cafc5"
                fontSize="12"
                textAnchor="end"
              >
                {logScale ? `10^${Number(value.toFixed(2))}` : value.toFixed(2)}
              </text>
            </g>
          );
        })}

        {/* Vertical grid */}

        {Array.from({ length: 7 }, (_, i) => {
          const value = xMin + (i / 6) * (xMax - xMin);

          return (
            <g key={`x-${i}`}>
              <line
                x1={X(value)}
                x2={X(value)}
                y1={TOP}
                y2={H - BOTTOM}
                stroke="#24344c"
                strokeDasharray="3 7"
              />

              <text
                x={X(value)}
                y={H - BOTTOM + 20}
                fill="#9cafc5"
                fontSize="12"
                textAnchor="middle"
              >
                {Number(value.toFixed(1))}
              </text>
            </g>
          );
        })}

        {/* Data series */}

        {series.map((item) => (
          <path
            key={item.label}
            d={makePath(item.points)}
            fill="none"
            stroke={item.color}
            strokeWidth={2.1}
            strokeLinejoin="round"
            strokeLinecap="round"
            strokeDasharray={item.dashed ? '7 5' : undefined}
          />
        ))}

        {/* Error threshold */}

        {thresholdValue !== undefined &&
          Number.isFinite(thresholdValue) &&
          thresholdValue >= yMin &&
          thresholdValue <= yMax && (
            <g>
              <line
                x1={LEFT}
                x2={W - RIGHT}
                y1={Y(thresholdValue)}
                y2={Y(thresholdValue)}
                stroke="#f4b76b"
                strokeDasharray="6 5"
                strokeWidth={1.5}
              />

              <text
                x={W - RIGHT - 8}
                y={Y(thresholdValue) - 8}
                fill="#f4b76b"
                fontSize="12"
                textAnchor="end"
              >
                Δ = {threshold}
              </text>
            </g>
          )}

        {/* First threshold crossing */}

        {crossing != null && crossing >= xMin && crossing <= xMax && (
          <g>
            <line
              x1={X(crossing)}
              x2={X(crossing)}
              y1={TOP}
              y2={H - BOTTOM}
              stroke="#f87171"
              strokeDasharray="5 5"
              strokeWidth={1.5}
            />

            <text
              x={X(crossing)}
              y={TOP - 10}
              fill="#f87171"
              fontSize="12"
              textAnchor={crossing > (xMin + xMax) / 2 ? 'end' : 'start'}
            >
              T = {crossing}
            </text>
          </g>
        )}

        {/* Axis labels */}

        <text
          x={W / 2}
          y={H - 5}
          fill="#9cafc5"
          fontSize="13"
          textAnchor="middle"
        >
          {xLabel}
        </text>

        <text x={LEFT} y={17} fill="#9cafc5" fontSize="13">
          {yLabel}
        </text>
      </svg>

      <div className="chart-footer">
        {series.map((item) => (
          <span key={item.label} style={{ color: item.color }}>
            {item.dashed ? '┄ ' : '━ '}
            {item.label}
          </span>
        ))}
      </div>
    </>
  );
}
