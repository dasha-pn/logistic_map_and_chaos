"""Feigenbaum universality, period-doubling cascade, and floating-point limits.

Part III (Block B): Population Modeling, Universality & Chaos Control.
Framework-independent numerical routines; no FastAPI or plotting imports.
"""
from __future__ import annotations

from math import isfinite, sqrt
import numpy as np
from scipy.optimize import brentq, root

from .cycles import iterate_with_multiplier, period_doubling_threshold
from .logistic import trajectory

# Reference Feigenbaum constants for the quadratic universality class.
FEIGENBAUM_DELTA = 4.66920160910299067185320382
FEIGENBAUM_ALPHA = 2.50290787509589282228390287
ACCUMULATION_POINT_R = 3.569945671870944901842


def _solve_higher_bifurcation(period: int, guess_r: float) -> dict:
    """Locate period-doubling threshold where f_r^period(x)=x and (f_r^period)'(x)=-1."""
    if period in (4, 8, 16):
        return period_doubling_threshold(period)

    def equations(values):
        x, r = map(float, values)
        y, m = x, 1.0
        for _ in range(period):
            m *= r * (1.0 - 2.0 * y)
            y = r * y * (1.0 - y)
        return np.array([y - x, m + 1.0])

    # Critical point x = 0.5 is close to the active branch near superstable cycles.
    solution = root(equations, [0.5, guess_r], tol=1e-13)
    x, r = map(float, solution.x)
    residual = float(np.max(np.abs(equations([x, r]))))
    if not (0.0 < x < 1.0 and 3.0 < r <= 4.0) or residual > 1e-7:
        raise RuntimeError(f"Failed to converge for period={period} (residual={residual})")

    points = trajectory(r, x, period)[:-1]
    return {
        "period": period,
        "r": r,
        "points": points,
        "multiplier": float(equations([x, r])[1] - 1.0),
        "residual": residual,
        "method": "numerical_newton_with_feigenbaum_extrapolation",
    }


def feigenbaum_bifurcation_cascade(max_doublings: int = 6) -> dict:
    """Compute period-doubling thresholds r_k and Feigenbaum ratios delta_k.

    Convention:
        k = 0: r_0 = 3.0            (period 1 -> 2)
        k = 1: r_1 = 1 + sqrt(6)    (period 2 -> 4)
        k = 2: r_2 ~ 3.544090360    (period 4 -> 8)
        ...
        delta_k = (r_k - r_{k-1}) / (r_{k+1} - r_k)
    """
    if isinstance(max_doublings, bool) or not isinstance(max_doublings, int) or not 2 <= max_doublings <= 7:
        raise ValueError("max_doublings must be an integer in [2, 7]")

    thresholds: list[dict] = [
        {
            "k": 0,
            "period_losing_stability": 1,
            "period_emerging": 2,
            "r": 3.0,
            "residual": 0.0,
            "source": "analytic",
        },
        {
            "k": 1,
            "period_losing_stability": 2,
            "period_emerging": 4,
            "r": 1.0 + sqrt(6.0),
            "residual": 0.0,
            "source": "analytic",
        },
    ]

    for k in range(2, max_doublings + 1):
        period = 1 << k
        if period in (4, 8, 16):
            res = period_doubling_threshold(period)
        else:
            r_prev = thresholds[-1]["r"]
            r_prev2 = thresholds[-2]["r"]
            guess_r = r_prev + (r_prev - r_prev2) / FEIGENBAUM_DELTA
            res = _solve_higher_bifurcation(period, guess_r)

        thresholds.append({
            "k": k,
            "period_losing_stability": period,
            "period_emerging": 2 * period,
            "r": float(res["r"]),
            "residual": float(res["residual"]),
            "source": "numerical",
        })

    ratios: list[dict] = []
    for k in range(1, len(thresholds) - 1):
        diff_prev = thresholds[k]["r"] - thresholds[k - 1]["r"]
        diff_next = thresholds[k + 1]["r"] - thresholds[k]["r"]
        delta_k = diff_prev / diff_next
        abs_err = abs(delta_k - FEIGENBAUM_DELTA)
        rel_err_pct = 100.0 * abs_err / FEIGENBAUM_DELTA
        r_inf_est = thresholds[k + 1]["r"] + diff_next / (FEIGENBAUM_DELTA - 1.0)
        ratios.append({
            "k": k,
            "period_triple": f"{1 << (k - 1)}->{1 << k}->{1 << (k + 1)}",
            "delta_k": delta_k,
            "absolute_error": abs_err,
            "relative_error_percent": rel_err_pct,
            "step_width": diff_next,
            "estimated_r_infinity": r_inf_est,
        })

    return {
        "reference_delta": FEIGENBAUM_DELTA,
        "reference_r_infinity": ACCUMULATION_POINT_R,
        "thresholds": thresholds,
        "ratios": ratios,
        "interpretation": (
            "Successive parameter intervals shrink geometrically at rate "
            "delta ~ 4.6692. At higher doublings, float64 conditioning limits "
            "further direct root accuracy."
        ),
    }


def superstable_threshold(k: int, bracket: tuple[float, float]) -> dict:
    """Find superstable parameter r_tilde_k where f_r^(2^k)(0.5) = 0.5."""
    if isinstance(k, bool) or not isinstance(k, int) or not 0 <= k <= 10:
        raise ValueError("k must be an integer in [0, 10]")
    period = 1 << k

    if k == 0:
        return {"k": 0, "period": 1, "r": 2.0, "residual": 0.0, "source": "analytic"}
    if k == 1:
        return {"k": 1, "period": 2, "r": 1.0 + sqrt(5.0), "residual": 0.0, "source": "analytic"}

    def g(r_val: float) -> float:
        y, _ = iterate_with_multiplier(0.5, float(r_val), period)
        return y - 0.5

    r_star = float(brentq(g, bracket[0], bracket[1], xtol=1e-15, rtol=1e-15, maxiter=200))
    return {
        "k": k,
        "period": period,
        "r": r_star,
        "residual": abs(g(r_star)),
        "source": "numerical_brentq",
    }


def feigenbaum_superstable_cascade(max_k: int = 8) -> dict:
    """Compute superstable 2^k-cycle parameters and their Feigenbaum ratios.

    Because f_r^(2^k)(0.5) - 0.5 = 0 is a 1D scalar root problem without
    second-order derivative conditioning loss, it resolves more doublings
    in float64 than the 2D bifurcation system.
    """
    if isinstance(max_k, bool) or not isinstance(max_k, int) or not 2 <= max_k <= 9:
        raise ValueError("max_k must be an integer in [2, 9]")

    items = [
        superstable_threshold(0, (1.5, 2.5)),
        superstable_threshold(1, (3.1, 3.3)),
    ]

    # Known tight brackets for k=2, 3, then extrapolate brackets for k >= 4.
    known_brackets = {
        2: (3.49, 3.51),
        3: (3.554, 3.555),
    }

    for k in range(2, max_k + 1):
        if k in known_brackets:
            bracket = known_brackets[k]
        else:
            r_prev = items[-1]["r"]
            r_prev2 = items[-2]["r"]
            step = (r_prev - r_prev2) / FEIGENBAUM_DELTA
            center = r_prev + step
            bracket = (center - 0.35 * step, center + 0.35 * step)
        items.append(superstable_threshold(k, bracket))

    ratios = []
    for k in range(1, len(items) - 1):
        diff_prev = items[k]["r"] - items[k - 1]["r"]
        diff_next = items[k + 1]["r"] - items[k]["r"]
        delta_k = diff_prev / diff_next
        abs_err = abs(delta_k - FEIGENBAUM_DELTA)
        # Approximate float64 roundoff sensitivity in ratio delta_k:
        # |d(delta_k)| ~ 2 * eps_mach * (1 + delta_k) / diff_next
        eps_mach = float(np.finfo(np.float64).eps)
        roundoff_sensitivity = 2.0 * eps_mach * (1.0 + abs(delta_k)) / diff_next
        ratios.append({
            "k": k,
            "periods": f"2^{k - 1}, 2^{k}, 2^{k + 1}",
            "delta_k": delta_k,
            "absolute_error": abs_err,
            "relative_error_percent": 100.0 * abs_err / FEIGENBAUM_DELTA,
            "interval_width": diff_next,
            "float64_roundoff_bound": roundoff_sensitivity,
        })

    return {
        "reference_delta": FEIGENBAUM_DELTA,
        "reference_r_infinity": ACCUMULATION_POINT_R,
        "superstable_points": items,
        "ratios": ratios,
        "interpretation": (
            "Superstable parameters satisfy f_r^(2^k)(1/2) = 1/2 and share "
            "the universal Feigenbaum scaling rate delta. Once interval widths "
            "approach 10^-7, float64 subtraction cancellation degrades delta_k."
        ),
    }
