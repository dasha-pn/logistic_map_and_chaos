"""Pure mathematical functions for Part I of the logistic map project.

No FastAPI or visualization imports: usable in notebooks, scripts and tests.
"""
from __future__ import annotations
from math import isfinite


def validate_r(r: float) -> None:
    if not isfinite(r) or not 0 <= r <= 4:
        raise ValueError('r must be finite and in [0,4]')


def validate_x(x: float) -> None:
    if not isfinite(x) or not 0 <= x <= 1:
        raise ValueError('x must be finite and in [0,1]')


def logistic_map(x: float, r: float) -> float:
    validate_r(r)
    validate_x(x)
    return r * x * (1 - x)


def derivative(x: float, r: float) -> float:
    validate_r(r)
    validate_x(x)
    return r * (1 - 2 * x)


def trajectory(r: float, x0: float, steps: int) -> list[float]:
    validate_r(r)
    validate_x(x0)
    if not isinstance(steps, int) or isinstance(steps, bool) or not 0 <= steps <= 100_000:
        raise ValueError('steps must be an integer between 0 and 100000')
    result = [x0]
    for _ in range(steps):
        result.append(r * result[-1] * (1 - result[-1]))
    return result


def fixed_points(r: float) -> list[dict]:
    validate_r(r)
    values = [0.0]
    if r > 1:
        values.append(1 - 1 / r)
    out = []
    for x in values:
        multiplier = derivative(x, r)
        magnitude = abs(multiplier)
        classification = ('nonhyperbolic_attracting'
                          if (r == 1.0 and x == 0.0) or (r == 3.0 and x > 0.0)
                          else 'nonhyperbolic' if abs(magnitude - 1) <= 1e-12
                          else 'attracting' if magnitude < 1 else 'repelling')
        out.append({'x': x, 'multiplier': multiplier, 'classification': classification,
                    'stability_domain': '[0,1]',
                    'note': ('attracting only relative to [0,1], not on R'
                             if r == 1.0 and x == 0.0 else
                             'nonhyperbolic, asymptotically stable via second iterate'
                             if r == 3.0 and x > 0.0 else None)})
    return out


def cobweb(r: float, x0: float, steps: int) -> list[dict]:
    orbit = trajectory(r, x0, steps)
    segments = []
    for i in range(steps):
        x, y = orbit[i], orbit[i+1]
        segments.append({'x1': x, 'y1': x, 'x2': x, 'y2': y})
        segments.append({'x1': x, 'y1': y, 'x2': y, 'y2': y})
    return segments
