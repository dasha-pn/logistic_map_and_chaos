
"""Sensitivity analysis for the logistic map.

Comparison of:
1. Direct trajectory differences.
2. Exact nonlinear perturbation recurrence.
3. Linear variational recurrence.
"""

from math import isfinite

from .logistic import logistic_map, derivative
from .validation import validate_r, validate_x


def sensitivity_analysis(
    r: float = 3.9,
    x0: float = 0.3,
    epsilon0: float = 1e-6,
    steps: int = 60,
    threshold: float = 0.01,
) -> dict:
    """Compare three methods of perturbation evolution."""

    validate_r(r)
    validate_x(x0)

    if not isfinite(epsilon0) or epsilon0 == 0:
        raise ValueError(
            "epsilon0 must be finite and nonzero"
        )

    if (
        not isinstance(steps, int)
        or isinstance(steps, bool)
        or not 1 <= steps <= 300
    ):
        raise ValueError(
            "steps must be an integer in [1, 300]"
        )

    if not isfinite(threshold) or not 0 < threshold <= 1:
        raise ValueError(
            "threshold must be finite and in (0, 1]"
        )

    x = float(x0)
    y = float(x0 + epsilon0)

    validate_x(y)

    # Use the actual representable initial difference.
    actual_epsilon0 = y - x

    if actual_epsilon0 == 0:
        raise ValueError(
            "Initial perturbation is below floating-point resolution"
        )

    # Nonlinear and linear perturbation models.
    nonlinear = actual_epsilon0
    linear = actual_epsilon0

    global_bound = abs(actual_epsilon0)

    samples = []

    first_threshold_crossing = None
    max_nonlinear_discrepancy = 0.0
    max_bound_violation = 0.0

    for n in range(steps + 1):

        direct = y - x

        nonlinear_discrepancy = abs(
            direct - nonlinear
        )

        linear_discrepancy = abs(
            direct - linear
        )

        bound_violation = max(
            0.0,
            abs(direct) - global_bound,
        )

        max_nonlinear_discrepancy = max(
            max_nonlinear_discrepancy,
            nonlinear_discrepancy,
        )

        max_bound_violation = max(
            max_bound_violation,
            bound_violation,
        )

        if (
            first_threshold_crossing is None
            and abs(direct) >= threshold
        ):
            first_threshold_crossing = n

        slope = derivative(x, r)

        # Exact one-step residual of the linearization.
        quadratic_remainder = r * direct**2

        samples.append({
            "step": n,
            "original": x,
            "perturbed": y,
            "direct_perturbation": direct,
            "nonlinear_perturbation": nonlinear,
            "linear_perturbation": linear,
            "absolute_difference": abs(direct),
            "nonlinear_discrepancy": nonlinear_discrepancy,
            "linear_discrepancy": linear_discrepancy,
            "quadratic_remainder": quadratic_remainder,
            "global_bound": global_bound,
            "derivative": slope,
        })

        if n == steps:
            break

        # Method 2: exact perturbation recurrence.
        nonlinear = (
            slope * nonlinear
            - r * nonlinear**2
        )

        # Method 3: linear variational recurrence.
        linear = slope * linear

        # Method 1: independent trajectories.
        x = logistic_map(x, r)
        y = logistic_map(y, r)

        global_bound = min(
            1.0,
            global_bound * r,
        )

    return {
        "r": r,
        "x0": x0,
        "requested_epsilon0": epsilon0,
        "actual_epsilon0": actual_epsilon0,
        "steps": steps,
        "threshold": threshold,
        "first_threshold_crossing": first_threshold_crossing,
        "max_nonlinear_discrepancy": max_nonlinear_discrepancy,
        "max_bound_violation": max_bound_violation,
        "samples": samples,
        "interpretation": (
            "The nonlinear recurrence agrees with direct "
            "trajectory subtraction in exact arithmetic. "
            "Floating-point rounding can cause disagreement "
            "after many chaotic iterations. The linear "
            "recurrence describes infinitesimal perturbations "
            "and need not remain accurate for finite errors."
        ),
    }


if __name__ == "__main__":

    print("SENSITIVITY TO INITIAL CONDITIONS")
    print("=" * 85)

    for r in [2.5, 3.2, 3.83, 3.9, 4.0]:

        result = sensitivity_analysis(
            r=r,
            x0=0.3,
            epsilon0=1e-6,
            steps=40,
        )

        print(f"\nr = {r}")

        print(
            "Actual initial perturbation:",
            f"{result['actual_epsilon0']:.8e}",
        )

        print(
            "First threshold crossing:",
            result["first_threshold_crossing"],
        )

        print(
            "Maximum nonlinear discrepancy:",
            f"{result['max_nonlinear_discrepancy']:.6e}",
        )

        print(
            "Maximum bound violation:",
            f"{result['max_bound_violation']:.6e}",
        )

        print("-" * 85)

        print(
            f"{'n':>4} | "
            f"{'Direct':>14} | "
            f"{'Nonlinear':>14} | "
            f"{'Linear':>14}"
        )

        for row in result["samples"][::5]:

            print(
                f"{row['step']:4d} | "
                f"{row['direct_perturbation']:14.6e} | "
                f"{row['nonlinear_perturbation']:14.6e} | "
                f"{row['linear_perturbation']:14.6e}"
            )
