
"""Final predictability experiments for Part II."""

import csv
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np


ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(ROOT / "backend"))

from app.math.predictability import predictability_analysis
from app.math.sensitivity import sensitivity_analysis


MATH_DIR = ROOT / "math"
RESULTS_DIR = ROOT / "research_results"

MATH_DIR.mkdir(exist_ok=True)
RESULTS_DIR.mkdir(exist_ok=True)


def generate_predictability_figures():

    threshold = 0.01
    x0 = 0.3

    precision_values = list(range(3, 14))

    results = []

    # Experiment 1:
    # Predictability horizon versus initial precision.

    for p in precision_values:

        epsilon = 10.0**(-p)

        result = predictability_analysis(
            r=4.0,
            x0=x0,
            epsilon0=epsilon,
            threshold=threshold,
            steps=100,
        )

        results.append({
            "precision_digits": p,
            "requested_epsilon0": epsilon,
            "actual_epsilon0": result["epsilon0"],
            "lyapunov_exponent": result[
                "lyapunov_exponent"
            ],
            "theoretical_horizon": result[
                "theoretical_horizon"
            ],
            "exact_lambda_horizon": (
                np.log(threshold / epsilon)
                / np.log(2)
            ),
            "linear_horizon": result[
                "linear_horizon"
            ],
            "observed_horizon": result[
                "observed_horizon"
            ],
            "rigorous_lower_bound": result[
                "rigorous_lower_bound"
            ],
            "absolute_prediction_error": result[
                "absolute_prediction_error"
            ],
        })

    # Experiment 2:
    # Compare predictability estimates across regimes.

    regime_results = []

    for r in [2.5, 3.2, 3.83, 3.9, 4.0]:

        result = predictability_analysis(
            r=r,
            x0=x0,
            epsilon0=1e-6,
            threshold=threshold,
            steps=100,
        )

        regime_results.append({
            "r": r,
            "x0": x0,
            "epsilon0": result["epsilon0"],
            "threshold": threshold,
            "lyapunov_exponent": result[
                "lyapunov_exponent"
            ],
            "theoretical_horizon": result[
                "theoretical_horizon"
            ],
            "linear_horizon": result[
                "linear_horizon"
            ],
            "observed_horizon": result[
                "observed_horizon"
            ],
            "rigorous_lower_bound": result[
                "rigorous_lower_bound"
            ],
            "absolute_prediction_error": result[
                "absolute_prediction_error"
            ],
        })

    # Save CSV data.

    for filename, rows in [
        ("predictability_precision.csv", results),
        ("predictability_regimes.csv", regime_results),
    ]:

        with (RESULTS_DIR / filename).open(
            "w",
            newline="",
            encoding="utf-8",
        ) as file:

            writer = csv.DictWriter(
                file,
                fieldnames=list(rows[0].keys()),
            )

            writer.writeheader()
            writer.writerows(rows)

        print(f"Saved: research_results/{filename}")

    # Create the final figure.

    fig, axes = plt.subplots(
        1, 2,
        figsize=(13, 5),
    )

    # Graph 1: Initial precision and horizon.

    ax = axes[0]

    p_values = [
        row["precision_digits"]
        for row in results
    ]

    exact = [
        row["exact_lambda_horizon"]
        for row in results
    ]

    linear = [
        row["linear_horizon"]
        for row in results
    ]

    observed = [
        row["observed_horizon"]
        for row in results
    ]

    lower = [
        row["rigorous_lower_bound"]
        for row in results
    ]

    ax.plot(
        p_values,
        exact,
        color="#2563EB",
        linewidth=2,
        label=r"Theory: $\lambda=\ln 2$",
    )

    ax.plot(
        p_values,
        linear,
        color="#16A34A",
        marker="s",
        markersize=6,
        linestyle="--",
        label="Linear prediction",
    )

    ax.scatter(
        p_values,
        observed,
        color="#DC2626",
        marker="o",
        s=30,
        zorder=5,
        label="Observed horizon",
    )

    ax.plot(
        p_values,
        lower,
        color="#64748B",
        linestyle=":",
        linewidth=2,
        label="Rigorous lower bound",
    )

    ax.set_xlabel(
        r"Initial precision $p$: $\varepsilon_0=10^{-p}$"
    )

    ax.set_ylabel("Predictability horizon")

    ax.set_title("Initial Precision vs Predictability")

    ax.set_xticks(p_values)

    ax.grid(alpha=0.25)

    ax.legend(fontsize=8)

    # Graph 2: Evolution of finite perturbation
    # versus the exponential approximation.

    ax = axes[1]

    r = 3.9
    epsilon0 = 1e-6

    prediction = predictability_analysis(
        r=r,
        x0=x0,
        epsilon0=epsilon0,
        threshold=threshold,
        steps=40,
    )

    sensitivity = sensitivity_analysis(
        r=r,
        x0=x0,
        epsilon0=epsilon0,
        threshold=threshold,
        steps=40,
    )

    samples = sensitivity["samples"]

    n = np.array([
        row["step"]
        for row in samples
    ])

    direct = np.array([
        abs(row["direct_perturbation"])
        for row in samples
    ])

    linear_data = np.array([
        abs(row["linear_perturbation"])
        for row in samples
    ])

    exponent = prediction["lyapunov_exponent"]

    actual_epsilon = sensitivity["actual_epsilon0"]

    exponential = (
        abs(actual_epsilon)
        * np.exp(exponent * n)
    )

    ax.semilogy(
        n,
        np.where(direct > 0, direct, np.nan),
        color="#DC2626",
        linewidth=2,
        label="Observed perturbation",
    )

    ax.semilogy(
        n,
        np.where(
            linear_data > 0,
            linear_data,
            np.nan,
        ),
        color="#16A34A",
        linestyle="--",
        label="Linear recurrence",
    )

    ax.semilogy(
        n,
        exponential,
        color="#2563EB",
        linestyle=":",
        linewidth=2,
        label=r"$|\varepsilon_0|e^{\lambda n}$",
    )

    ax.axhline(
        threshold,
        color="black",
        linestyle="--",
        linewidth=1,
        label=r"Threshold $\Delta=0.01$",
    )

    observed_horizon = prediction["observed_horizon"]

    theoretical_horizon = prediction[
        "theoretical_horizon"
    ]

    if observed_horizon is not None:

        ax.axvline(
            observed_horizon,
            color="#DC2626",
            linestyle="-.",
            alpha=0.7,
            label=f"Observed T = {observed_horizon}",
        )

    if theoretical_horizon is not None:

        ax.axvline(
            theoretical_horizon,
            color="#2563EB",
            linestyle="-.",
            alpha=0.7,
            label=(
                f"Theoretical T = "
                f"{theoretical_horizon:.2f}"
            ),
        )

    ax.set_xlabel("Iteration n")

    ax.set_ylabel("Absolute perturbation")

    ax.set_title("Predictability Horizon for r = 3.9")

    ax.grid(alpha=0.25)

    ax.legend(fontsize=8, loc="upper left")

    fig.tight_layout()

    fig.savefig(
        MATH_DIR / "predictability_horizon.png",
        dpi=300,
        bbox_inches="tight",
    )

    plt.close(fig)

    print("Saved: math/predictability_horizon.png")

    # Print the theoretical and empirical slopes.

    empirical_p = [
        row["precision_digits"]
        for row in results
        if row["observed_horizon"] is not None
    ]

    empirical_t = [
        row["observed_horizon"]
        for row in results
        if row["observed_horizon"] is not None
    ]

    theoretical_slope = np.log(10) / np.log(2)

    print("\nPRECISION ANALYSIS")
    print("=" * 50)

    print(
        "Theoretical slope:",
        f"{theoretical_slope:.6f}",
    )

    if len(empirical_p) >= 2:

        slope, intercept = np.polyfit(
            empirical_p,
            empirical_t,
            1,
        )

        print(
            "Empirical slope:",
            f"{slope:.6f}",
        )

        print(
            "Absolute slope error:",
            f"{abs(slope - theoretical_slope):.6f}",
        )

        print(
            "Relative slope error:",
            f"{100 * abs(slope - theoretical_slope) / theoretical_slope:.4f}%",
        )

    print("=" * 50)

    print("All predictability experiments completed.")


if __name__ == "__main__":
    generate_predictability_figures()
