"""Reproducible theory-versus-computation checks for Part I.

These are finite-precision experiments, not formal existence proofs.
This module intentionally has no FastAPI, plotting or frontend dependencies.
"""
from __future__ import annotations
from math import sqrt
from .cycles import detect_attracting_period, period_doubling_threshold

# Choose sample parameters strictly inside successive attracting windows,
# away from bifurcation thresholds where convergence can be arbitrarily slow.
CASES = ((2.5, 1), (3.2, 2), (3.5, 4), (3.55, 8), (3.566, 16))


def validation_summary(transient: int = 10_000, tolerance: float = 1e-8) -> dict:
    """Compare theoretical windows, detected periods and numerical residuals."""
    if isinstance(transient, bool) or not isinstance(transient, int) or not 100 <= transient <= 100_000:
        raise ValueError('transient must be an integer in [100, 100000]')
    from math import isfinite
    if not isfinite(tolerance) or not 0 < tolerance <= 1e-3:
        raise ValueError('tolerance must belong to (0, 1e-3]')

    boundaries = [
        {'period_losing_stability': 1, 'r': 3.0, 'method': 'analytic', 'residual': 0.0},
        {'period_losing_stability': 2, 'r': 1 + sqrt(6), 'method': 'analytic', 'residual': 0.0},
    ]
    for period in (4, 8, 16):
        d = period_doubling_threshold(period)
        boundaries.append({'period_losing_stability': period, 'r': d['r'],
                           'method': 'numerical', 'residual': d['residual']})

    regimes = []
    for r, expected in CASES:
        result = detect_attracting_period(r, transient=transient, tolerance=tolerance)
        observed = result['period']
        regimes.append({'r': r, 'predicted_period': expected,
                        'observed_period': observed,
                        'matched': observed == expected,
                        'multiplier': result['multiplier'],
                        'max_return_difference': result['max_difference'],
                        'status': result['status']})
    return {'thresholds': boundaries, 'regimes': regimes,
            'all_regimes_match': all(row['matched'] for row in regimes),
            'transient': transient, 'tolerance': tolerance,
            'interpretation': ('Finite-precision consistency checks for selected attracting windows. '
                               'Not a proof of chaos or of the existence of higher cycles.')}
