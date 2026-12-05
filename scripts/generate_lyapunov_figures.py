
"""Generate reproducible Lyapunov figures for Part II."""

import csv
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(ROOT / "backend"))

from app.math.lyapunov import lyapunov_exponent


MATH_DIR = ROOT / "math"
RESULTS_DIR = ROOT / "research_results"

MATH_DIR.mkdir(exist_ok=True)
RESULTS_DIR.mkdir(exist_ok=True)


def generate_spectrum():
    """Compute the Lyapunov exponent over parameter space."""

    r_values = np.linspace(2.5, 4.0, 6000)

    x0 = 0.3
    transient = 3000
    iterations = 5000

    # Vectorized calculation for all parameter values.
    x = np.full_like(r_values, x0)

    for _ in range(transient):
        x = r_values * x * (1.0 - x)

    log_sum = np.zeros_like(r_values)

    with np.errstate(divide="ignore"):
        for _ in range(iterations):
            slopes = np.abs(
                r_values * (1.0 - 2.0 * x)
            )

            log_sum += np.log(slopes)

            x = r_values * x * (1.0 - x)

    exponents = log_sum / iterations

    # Save reproducible numerical results.
    output = RESULTS_DIR / "lyapunov_spectrum.csv"

    with output.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)

        writer.writerow([
            "r",
            "lyapunov_exponent",
            "x0",
            "transient",
            "iterations",
        ])

        for r, exponent in zip(r_values, exponents):
            writer.writerow([
                r,
                exponent,
                x0,
                transient,
                iterations,
            ])

    # Figure.
    fig, ax = plt.subplots(figsize=(12, 5))

    finite = np.isfinite(exponents)
    negative = finite & (exponents < 0)
    positive = finite & (exponents >= 0)

    ax.scatter(
        r_values[negative],
        exponents[negative],
        s=2,
        color="#2563EB",
        label="Negative exponent",
    )

    ax.scatter(
        r_values[positive],
        exponents[positive],
        s=2,
        color="#DC2626",
        label="Non-negative exponent",
    )

    ax.axhline(
        0,
        color="black",
        linewidth=0.8,
        linestyle="--",
        label=r"$\lambda=0$",
    )

    thresholds = [
        (3.0, r"$r_1$"),
        (1 + np.sqrt(6), r"$r_2$"),
        (3.544090360, r"$r_3$"),
        (3.569945672, r"$r_\infty$"),
    ]

    for r, label in thresholds:
        ax.axvline(
            r,
            color="gray",
            linestyle=":",
            linewidth=0.8,
        )

        ax.text(
            r,
            0.76,
            label,
            rotation=90,
            horizontalalignment="right",
            verticalalignment="top",
            fontsize=9,
        )

    ax.scatter(
        [4.0],
        [np.log(2)],
        s=40,
        marker="D",
        color="green",
        zorder=5,
        label=r"Exact value $\ln 2$",
    )

    ax.set_xlabel("Growth parameter r")
    ax.set_ylabel(r"Lyapunov exponent $\lambda$")
    ax.set_title(
        "Lyapunov Exponent of the Logistic Map"
    )

    ax.set_xlim(2.5, 4.02)
    ax.set_ylim(-2.5, 0.8)

    ax.grid(alpha=0.2)
    ax.legend(loc="lower left", fontsize=9)

    fig.tight_layout()

    fig.savefig(
        MATH_DIR / "lyapunov_spectrum.png",
        dpi=300,
        bbox_inches="tight",
    )

    plt.close(fig)

    print("Saved: math/lyapunov_spectrum.png")
    print("Saved: research_results/lyapunov_spectrum.csv")


def generate_convergence():
    """Investigate sensitivity to the averaging length N."""

    iteration_counts = [
        10, 30, 100, 300,
        1000, 3000, 10000, 30000,
        100000,
    ]

    exact = np.log(2)
    initial_conditions = [0.2, 0.3, 0.271828]

    fig, axes = plt.subplots(
        1, 2,
        figsize=(12, 4.5),
    )

    rows = []

    for x0 in initial_conditions:

        estimates = [
            lyapunov_exponent(
                r=4.0,
                x0=x0,
                iterations=n,
                transient=1000,
            )
            for n in iteration_counts
        ]

        errors = np.abs(
            np.asarray(estimates) - exact
        )

        for n, estimate, error in zip(
            iteration_counts,
            estimates,
            errors,
        ):
            rows.append([
                x0,
                n,
                1000,
                estimate,
                exact,
                error,
            ])

        axes[0].plot(
            iteration_counts,
            estimates,
            marker="o",
            label=f"x0 = {x0}",
        )

        axes[1].loglog(
            iteration_counts,
            errors,
            marker="o",
            label=f"x0 = {x0}",
        )

    axes[0].axhline(
        exact,
        color="black",
        linestyle="--",
        label=r"Exact $\ln 2$",
    )

    axes[0].set_xscale("log")
    axes[0].set_xlabel("Number of iterations N")
    axes[0].set_ylabel(r"Estimated $\lambda_N$")
    axes[0].set_title("Convergence for r = 4")

    axes[1].set_xlabel("Number of iterations N")
    axes[1].set_ylabel("Absolute error")
    axes[1].set_title(
        "Error relative to the exact exponent"
    )

    for ax in axes:
        ax.grid(alpha=0.25)
        ax.legend(fontsize=8)

    fig.tight_layout()

    fig.savefig(
        MATH_DIR / "lyapunov_convergence.png",
        dpi=300,
        bbox_inches="tight",
    )

    plt.close(fig)

    with (
        RESULTS_DIR / "lyapunov_convergence.csv"
    ).open("w", newline="", encoding="utf-8") as f:

        writer = csv.writer(f)

        writer.writerow([
            "x0",
            "iterations",
            "transient",
            "numerical_exponent",
            "exact_exponent",
            "absolute_error",
        ])

        writer.writerows(rows)

    print("Saved: math/lyapunov_convergence.png")
    print("Saved: research_results/lyapunov_convergence.csv")


if __name__ == "__main__":
    print("PART II: LYAPUNOV EXPERIMENTS")
    print("=" * 50)

    generate_spectrum()
    generate_convergence()

    print("=" * 50)
    print("All figures generated successfully.")
