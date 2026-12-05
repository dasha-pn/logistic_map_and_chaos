
"""Predictability horizon analysis for the logistic map."""

from math import log, log10, isfinite

from .lyapunov import lyapunov_exponent
from .sensitivity import sensitivity_analysis
from .logistic import derivative, logistic_map


def theoretical_horizon(
    exponent: float,
    epsilon0: float,
    threshold: float = 0.01,
) -> float | None:
    """Estimate the asymptotic predictability horizon."""

    if not isfinite(epsilon0) or epsilon0 == 0:
        raise ValueError("epsilon0 must be finite and nonzero")

    if not isfinite(threshold) or not 0 < threshold <= 1:
        raise ValueError("Invalid threshold")

    error = abs(epsilon0)

    if error >= threshold:
        return 0.0

    if not isfinite(exponent) or exponent <= 0:
        return None

    return (
        log(threshold) - log(error)
    ) / exponent


def predictability_analysis(
    r: float = 3.9,
    x0: float = 0.3,
    epsilon0: float = 1e-6,
    threshold: float = 0.01,
    steps: int = 100,
    iterations: int = 20000,
    transient: int = 3000,
) -> dict:
    """Compare theoretical, linear and observed horizons."""

    result = sensitivity_analysis(
        r=r,
        x0=x0,
        epsilon0=epsilon0,
        steps=steps,
        threshold=threshold,
    )

    initial_error = abs(
        result["actual_epsilon0"]
    )

    exponent = lyapunov_exponent(
        r=r,
        x0=x0,
        iterations=iterations,
        transient=transient,
    )

    predicted = theoretical_horizon(
        exponent,
        initial_error,
        threshold,
    )

    observed = result[
        "first_threshold_crossing"
    ]

    linear_horizon = None

    for row in result["samples"]:

        if abs(
            row["linear_perturbation"]
        ) >= threshold:

            linear_horizon = row["step"]
            break

    # Rigorous lower bound for the crossing time.
    # |epsilon_n| <= r**n * |epsilon_0|
    lower_bound = None

    if initial_error >= threshold:

        lower_bound = 0.0

    elif r > 1:

        lower_bound = (
            log(threshold) - log(initial_error)
        ) / log(r)

    prediction_error = None

    if predicted is not None and observed is not None:

        prediction_error = abs(
            predicted - observed
        )

    samples = []

    x = x0
    cumulative_log = 0.0
    critical_hit = False

    for n in range(steps + 1):

        finite_time_exponent = None

        if n > 0 and not critical_hit:
            finite_time_exponent = cumulative_log / n

        samples.append({
            "step": n,
            "finite_time_exponent": finite_time_exponent,
            "critical_derivative_encountered": critical_hit,
        })

        if n == steps:
            break

        slope = abs(derivative(x, r))

        if slope == 0:
            critical_hit = True

        elif not critical_hit:
            cumulative_log += log(slope)

        x = logistic_map(x, r)

    return {
        "r": r,
        "x0": x0,
        "epsilon0": initial_error,
        "threshold": threshold,
        "steps": steps,
        "iterations": iterations,
        "transient": transient,
        "lyapunov_exponent": (
            exponent if isfinite(exponent) else None
        ),
        "theoretical_horizon": predicted,
        "linear_horizon": linear_horizon,
        "observed_horizon": observed,
        "rigorous_lower_bound": lower_bound,
        "absolute_prediction_error": prediction_error,
        "finite_time_exponents": samples,
    }


if __name__ == "__main__":

    print("PREDICTABILITY HORIZON")
    print("=" * 80)

    for r in [2.5, 3.2, 3.83, 3.9, 4.0]:

        result = predictability_analysis(r=r)

        print(f"\nr = {r}")

        print(
            "Lyapunov exponent:",
            result["lyapunov_exponent"],
        )

        print(
            "Theoretical horizon:",
            result["theoretical_horizon"],
        )

        print(
            "Linear horizon:",
            result["linear_horizon"],
        )

        print(
            "Observed horizon:",
            result["observed_horizon"],
        )

        print(
            "Rigorous lower bound:",
            result["rigorous_lower_bound"],
        )

        print(
            "Absolute prediction error:",
            result["absolute_prediction_error"],
        )

    print("\n" + "=" * 80)
    print("Dependence on initial precision")
    print("=" * 80)

    for p in [3, 5, 7, 9, 11, 13]:

        result = predictability_analysis(
            r=4.0,
            epsilon0=10.0**(-p),
        )

        print(
            f"epsilon0 = 10^(-{p:2d}) | "
            f"Theory: "
            f"{result['theoretical_horizon']:.3f} | "
            f"Linear: {result['linear_horizon']} | "
            f"Observed: {result['observed_horizon']}"
        )
