
"""
Lyapunov exponent analysis for the discrete logistic map.
Part II: Chaos, Lyapunov Exponents and Predictability.
"""

from math import log, inf, isfinite

from .logistic import logistic_map, derivative
from .validation import validate_r, validate_x


def lyapunov_exponent(
    r: float,
    x0: float = 0.3,
    iterations: int = 10000,
    transient: int = 1000,
) -> float:
    """Estimate the Lyapunov exponent after a transient period.

    lambda_N = (1/N) * sum(log(abs(f'(x_n))))

    A zero derivative gives a finite-time estimate of -infinity.
    """

    validate_r(r)
    validate_x(x0)

    if (
        not isinstance(iterations, int)
        or isinstance(iterations, bool)
        or not 1 <= iterations <= 100_000
    ):
        raise ValueError(
            "iterations must be an integer in [1, 100000]"
        )

    if (
        not isinstance(transient, int)
        or isinstance(transient, bool)
        or not 0 <= transient <= 100_000
    ):
        raise ValueError(
            "transient must be an integer in [0, 100000]"
        )

    x = float(x0)

    # Discard the transient part of the trajectory.
    for _ in range(transient):
        x = logistic_map(x, r)

    log_sum = 0.0

    # Calculate the average logarithmic expansion.
    for _ in range(iterations):
        slope = abs(derivative(x, r))

        if slope == 0.0:
            return -inf

        log_sum += log(slope)

        x = logistic_map(x, r)

    return log_sum / iterations


def fixed_point_lyapunov(r: float, x_star: float) -> float:
    """Exact Lyapunov exponent on a fixed-point orbit."""

    validate_r(r)
    validate_x(x_star)

    if abs(logistic_map(x_star, r) - x_star) > 1e-10:
        raise ValueError("x_star must be a fixed point")

    slope = abs(derivative(x_star, r))

    if slope == 0.0:
        return -inf

    return log(slope)


def classify_lyapunov(
    exponent: float,
    tolerance: float = 1e-3,
) -> str:
    """Interpret a finite-time Lyapunov estimate.

    This is a numerical diagnostic, not a proof of chaos.
    """

    if not isfinite(tolerance) or tolerance <= 0:
        raise ValueError("tolerance must be finite and positive")

    if exponent == -inf:
        return "Critical derivative encountered"

    if not isfinite(exponent):
        raise ValueError("Invalid Lyapunov exponent")

    if exponent < -tolerance:
        return "Contracting: stable or periodic regime"

    if exponent > tolerance:
        return "Expanding: possible chaotic regime"

    return "Near zero: inconclusive or critical regime"


def lyapunov_spectrum(
    r_min: float = 2.5,
    r_max: float = 4.0,
    r_count: int = 500,
    x0: float = 0.3,
    iterations: int = 2000,
    transient: int = 1000,
) -> dict:
    """Compute Lyapunov estimates over a range of r values."""

    validate_r(r_min)
    validate_r(r_max)
    validate_x(x0)

    if r_min >= r_max:
        raise ValueError("r_min must be smaller than r_max")

    if (
        not isinstance(r_count, int)
        or isinstance(r_count, bool)
        or not 2 <= r_count <= 5000
    ):
        raise ValueError("r_count must be in [2, 5000]")

    r_values = [
        r_min + (r_max - r_min) * i / (r_count - 1)
        for i in range(r_count)
    ]

    exponents = [
        lyapunov_exponent(
            r=r,
            x0=x0,
            iterations=iterations,
            transient=transient,
        )
        for r in r_values
    ]

    return {
        "r_values": r_values,
        "lyapunov_values": [
            value if isfinite(value) else None
            for value in exponents
        ],
        "classifications": [
            classify_lyapunov(value)
            for value in exponents
        ],
        "iterations": iterations,
        "transient": transient,
        "x0": x0,
    }


if __name__ == "__main__":
    print("LYAPUNOV EXPONENT ANALYSIS")
    print("=" * 72)

    print(f"{'r':>6} | {'Lambda':>12} | Interpretation")
    print("-" * 72)

    for r in [2.5, 3.0, 3.2, 3.5, 3.83, 3.9, 4.0]:

        exponent = lyapunov_exponent(r)

        print(
            f"{r:6.3f} | "
            f"{exponent:12.6f} | "
            f"{classify_lyapunov(exponent)}"
        )

    print("=" * 72)

    exact = log(2)
    numerical = lyapunov_exponent(
        r=4.0,
        iterations=20000,
    )

    print("Validation for r = 4")
    print(f"Exact value:     {exact:.8f}")
    print(f"Numerical value: {numerical:.8f}")
    print(f"Absolute error:  {abs(numerical - exact):.8f}")
