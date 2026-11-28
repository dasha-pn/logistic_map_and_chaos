"""Finite-precision and transient-convergence diagnostics for the logistic map.

These tests illustrate *numerical evidence*, not a proof of chaos, period or convergence.
The functions are independent of the API/frontend and can be reused in notebooks.
"""
from __future__ import annotations

from math import isfinite
import numpy as np

from .validation import validate_r, validate_x


def transient_convergence(
    r: float,
    x0: float = 0.2,
    period: int = 1,
    transients: list[int] | None = None,
) -> dict:
    """Measure post-transient p-step return defects.

    For each N, report max_{0<=j<p} |x_{N+j+p} - x_{N+j}|.
    Smaller return defects suggest an attracting p-cycle, but can also occur
    for multiples of a primitive period, near intermittency, or accidentally.
    """
    validate_r(r)
    validate_x(x0)
    if isinstance(period, bool) or not isinstance(period, int) or period not in (1, 2, 4, 8, 16):
        raise ValueError('period must be one of 1, 2, 4, 8, 16')
    if transients is None:
        transients = [10, 30, 100, 300, 1000, 3000]
    if (not isinstance(transients, list) or not 1 <= len(transients) <= 30
            or any(isinstance(n, bool) or not isinstance(n, int) or n < 0 or n > 50_000
                   for n in transients)):
        raise ValueError('transients must be a nonempty list of integers in [0,50000], length <= 30')
    total = max(transients) + 2 * period
    states = [float(x0)]
    for _ in range(total):
        y = states[-1]
        states.append(float(r * y * (1.0 - y)))
    measurements = []
    for n in transients:
        defects = [abs(states[n + j + period] - states[n + j]) for j in range(period)]
        measurements.append({
            'transient': n,
            'max_return_error': max(defects),
            'mean_return_error': sum(defects) / period,
            'orbit_tail': states[n:n + period],
        })
    return {
        'r': r, 'x0': x0, 'period': period, 'measurements': measurements,
        'metric': 'max_{0<=j<p} abs(x[N+j+p]-x[N+j])',
        'interpretation': 'A finite return defect is a convergence diagnostic, not a proof of period or chaos.',
    }


def precision_divergence(
    r: float = 4.0,
    x0: float = 0.2,
    steps: int = 70,
    threshold: float = 0.01,
) -> dict:
    """Compare rounded IEEE-like float32 and float64 iterates, step by step.

    Difference includes initial quantization of x0 in float32. Near 4
    floating-point orbits can separate even though the formula is identical.
    """
    validate_r(r)
    validate_x(x0)
    if isinstance(steps, bool) or not isinstance(steps, int) or not 1 <= steps <= 300:
        raise ValueError('steps must be an integer in [1,300]')
    if not isinstance(threshold, (int, float)) or not isfinite(threshold) or not 0 < threshold <= 1:
        raise ValueError('threshold must be finite and in (0,1]')
    r32, r64 = np.float32(r), np.float64(r)
    x32, x64 = np.float32(x0), np.float64(x0)
    records = []
    first_exceeded = None
    for n in range(steps + 1):
        error = abs(float(x32) - float(x64))
        records.append({'step': n, 'float32': float(x32), 'float64': float(x64),
                        'absolute_difference': error})
        if first_exceeded is None and error >= threshold:
            first_exceeded = n
        if n < steps:
            x32 = np.float32(r32 * x32 * (np.float32(1.0) - x32))
            x64 = np.float64(r64 * x64 * (np.float64(1.0) - x64))
    return {
        'r': r, 'x0': x0, 'steps': steps, 'threshold': float(threshold),
        'first_threshold_crossing': first_exceeded, 'samples': records,
        'interpretation': ('Rounded arithmetic changes numerical orbits; crossing is not '
                           'a validated Lyapunov exponent or an intrinsic predictability horizon.'),
    }
