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


def period_two_cycle(r: float) -> dict:
    """Analytical prime period-2 cycle on [0, 1] for 3 < r <= 4.

    At r=3 the two algebraic roots coalesce into the fixed point 2/3,
    so it is not a genuine 2-cycle. A negative multiplier means its
    two-step return map reverses small deviations.
    """
    from math import sqrt

    validate_r(r)
    threshold = 1 + sqrt(6)
    if r <= 3:
        return {
            'r': r, 'exists': False, 'points': [], 'multiplier': None,
            'classification': 'does_not_exist',
            'stability_threshold': threshold,
            'note': 'At r=3 the two solutions merge at the fixed point 2/3.'
            if r == 3 else None,
        }
    discriminant = (r - 3) * (r + 1)
    x_minus = (r + 1 - sqrt(discriminant)) / (2 * r)
    x_plus = (r + 1 + sqrt(discriminant)) / (2 * r)
    # f'(x_minus) * f'(x_plus) = 4 + 2*r - r*r.
    multiplier = 4 + 2 * r - r * r
    if r < threshold:
        classification = 'attracting'
    elif r > threshold:
        classification = 'repelling'
    else:
        classification = 'nonhyperbolic'  # equality: linear test inconclusive
    return {
        'r': r, 'exists': True, 'points': [x_minus, x_plus],
        'multiplier': multiplier, 'classification': classification,
        'stability_threshold': threshold,
        'note': ('At the threshold |multiplier|=1; the linear criterion alone '
                 'does not determine nonlinear stability.') if r == threshold else None,
    }


# Step 4: numerical period-doubling cascade. Mathematical routines remain
# independent of FastAPI/React; SciPy is used only for a nonlinear system.

def iterate_with_multiplier(x: float, r: float, period: int) -> tuple[float, float]:
    """Compute f_r^period(x) and (f_r^period)'(x) by the chain rule."""
    validate_r(r)
    validate_x(x)
    if isinstance(period, bool) or not isinstance(period, int) or not 1 <= period <= 4096:
        raise ValueError('period must be an integer in [1, 4096]')
    y, multiplier = x, 1.0
    for _ in range(period):
        multiplier *= r * (1.0 - 2.0 * y)
        y = r * y * (1.0 - y)
        # Guard against tiny rounding excursions beyond [0, 1].
        y = min(1.0, max(0.0, y))
    return y, multiplier


def period_multiplier(points: list[float], r: float) -> float:
    """Multiplier of a supplied orbit in cyclic iteration order."""
    validate_r(r)
    if not points:
        raise ValueError('points must not be empty')
    multiplier = 1.0
    for x in points:
        validate_x(x)
        multiplier *= r * (1.0 - 2.0 * x)
    return multiplier


def detect_attracting_period(
    r: float, x0: float = 0.271828, transient: int = 3000,
    max_period: int = 32, tolerance: float = 1e-8,
) -> dict:
    """Empirical period detector; 'undetermined' is NOT proof of chaos.

    Tests candidate powers of two against 3 successive repeated blocks.
    Near bifurcations, transients may be much longer than this default.
    """
    validate_r(r)
    validate_x(x0)
    if (isinstance(transient, bool) or not isinstance(transient, int)
            or not 0 <= transient <= 100_000):
        raise ValueError('invalid transient')
    if (isinstance(max_period, bool) or not isinstance(max_period, int)
            or not 1 <= max_period <= 256 or max_period & (max_period - 1)):
        raise ValueError('max_period must be a power of 2 in [1,256]')
    if not isfinite(tolerance) or not 0 < tolerance <= 1e-3:
        raise ValueError('invalid tolerance')
    y = x0
    for _ in range(transient):
        y = r * y * (1.0 - y)
    tail = []
    for _ in range(4 * max_period):
        y = r * y * (1.0 - y)
        tail.append(y)
    period = 1
    while period <= max_period:
        checks = [abs(tail[-k] - tail[-k - period])
                  for k in range(1, 3 * period + 1)]
        if max(checks) < tolerance:
            points = tail[-period:]
            return {'r': r, 'period': period, 'status': 'detected',
                    'points': points,
                    'multiplier': period_multiplier(points, r),
                    'max_difference': max(checks), 'transient': transient,
                    'tolerance': tolerance}
        period *= 2
    return {'r': r, 'period': None, 'status': 'undetermined',
            'points': [], 'multiplier': None,
            'max_difference': None, 'transient': transient,
            'tolerance': tolerance}


# Numerical starting estimates specify which period-doubling branch is sought;
# they are not returned as calculated bifurcation parameters.
_PERIOD_DOUBLING_STARTS = {4: 3.54409, 8: 3.564407, 16: 3.568759}


def period_doubling_threshold(period: int) -> dict:
    """Solve f_r^p(x)=x, (f_r^p)'(x)=-1 for prime p=4,8,16.

    Because a Newton-type solver finds local roots, we verify period,
    parameter range and residuals before returning a candidate.
    """
    import numpy as np
    from scipy.optimize import root

    if isinstance(period, bool) or period not in _PERIOD_DOUBLING_STARTS:
        raise ValueError('period must be one of 4, 8, 16')
    guess_r = _PERIOD_DOUBLING_STARTS[period]

    def equations(values):
        x, r = map(float, values)
        if not (0 <= x <= 1 and 0 < r <= 4):
            # Solver may test an intermediate point outside the invariant domain.
            # Evaluate the polynomial recurrence directly to allow iteration.
            y, m = x, 1.0
            for _ in range(period):
                m *= r * (1 - 2 * y)
                y = r * y * (1 - y)
            return np.array([y - x, m + 1])
        y, m = iterate_with_multiplier(x, r, period)
        return np.array([y - x, m + 1])

    solution = root(equations, [0.5, guess_r], tol=1e-11)
    x, r = map(float, solution.x)
    residual = max(abs(float(v)) for v in equations([x, r]))
    if (not solution.success and residual > 1e-9) or residual > 1e-8:
        raise RuntimeError(f'nonlinear solve failed (residual={residual})')
    if not (0 < x < 1 and abs(r - guess_r) < 0.001):
        raise RuntimeError('unexpected root branch')
    points = trajectory(r, x, period)[:-1]
    # Reject a subharmonic solution masquerading as a period-p orbit.
    if any(abs(points[k] - x) < 1e-5 for k in (1, 2, 4, 8) if k < period):
        raise RuntimeError('non-primitive period found')
    multiplier = period_multiplier(points, r)
    return {'period': period, 'r': r, 'points': points,
            'multiplier': multiplier, 'residual': residual,
            'method': 'solve f^p(x)-x=0 and multiplier+1=0',
            'note': 'Numerical estimate of period-p cycle losing hyperbolic stability.'}
