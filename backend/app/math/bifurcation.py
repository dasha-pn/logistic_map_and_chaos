"""Vectorized bifurcation data for plotting in React (not a rendering module)."""
from __future__ import annotations
import numpy as np
from .validation import validate_r, validate_x

MAX_POINTS = 500_000


def bifurcation_data(
    r_min: float = 2.5,
    r_max: float = 4.0,
    r_count: int = 600,
    x0: float = 0.271828,
    transient: int = 1000,
    samples_per_r: int = 100,
) -> dict:
    """Return (r, x) pairs after discarding transients for each r.

    The returned finite orbit tails are samples, not an exact attractor.
    Arrays are aligned so the frontend can plot them as scatter points.
    """
    validate_r(r_min)
    validate_r(r_max)
    validate_x(x0)
    if not r_min < r_max:
        raise ValueError('r_min must be less than r_max')
    for name, value, low, high in (
        ('r_count', r_count, 2, 5000),
        ('transient', transient, 0, 100_000),
        ('samples_per_r', samples_per_r, 1, 1000),
    ):
        if isinstance(value, bool) or not isinstance(value, int) or not low <= value <= high:
            raise ValueError(f'{name} must be an integer between {low} and {high}')
    if r_count * samples_per_r > MAX_POINTS:
        raise ValueError(f'total output must not exceed {MAX_POINTS} points')

    parameters = np.linspace(r_min, r_max, r_count, dtype=np.float64)
    states = np.full(r_count, x0, dtype=np.float64)
    for _ in range(transient):
        states = parameters * states * (1 - states)
    # each column is an orbit, each row is a successive sample iteration
    tails = np.empty((samples_per_r, r_count), dtype=np.float64)
    for k in range(samples_per_r):
        states = parameters * states * (1 - states)
        tails[k, :] = states
    return {
        'r_min': r_min, 'r_max': r_max, 'r_count': r_count,
        'x0': x0, 'transient': transient, 'samples_per_r': samples_per_r,
        'total_points': r_count * samples_per_r,
        'r_values': np.tile(parameters, samples_per_r).tolist(),
        'x_values': tails.ravel().tolist(),
        'interpretation': 'Finite post-transient orbit samples; not proof of chaos.',
    }
