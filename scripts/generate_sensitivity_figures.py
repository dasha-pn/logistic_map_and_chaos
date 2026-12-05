
"""Reproducible sensitivity experiments for Part II."""

import csv
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(ROOT / "backend"))

from app.math.sensitivity import sensitivity_analysis
from app.math.logistic import logistic_map


MATH_DIR = ROOT / "math"
RESULTS_DIR = ROOT / "research_results"

MATH_DIR.mkdir(exist_ok=True)
RESULTS_DIR.mkdir(exist_ok=True)

COLORS = {
    "direct": "#2563EB",
    "nonlinear": "#16A34A",
    "linear": "#DC2626",
}


def positive_values(values):
    """Hide zeros on logarithmic scales."""

    array = np.asarray(values, dtype=float)

    return np.where(array > 0, array, np.nan)


def generate_trajectory_comparison():

    regimes = [
        (2.5, "Stable fixed point"),
        (3.2, "Period-2 cycle"),
        (3.83, "Period-3 window"),
        (3.9, "Chaotic regime"),
    ]

    fig, axes = plt.subplots(
        4, 2,
        figsize=(13, 13),
    )

    records = []

    for i, (r, name) in enumerate(regimes):

        result = sensitivity_analysis(
            r=r,
            x0=0.3,
            epsilon0=1e-6,
            steps=60,
        )

        rows = result["samples"]

        n = [row["step"] for row in rows]

        original = [
            row["original"] for row in rows
        ]

        perturbed = [
            row["perturbed"] for row in rows
        ]

        errors = [
            row["absolute_difference"] for row in rows
        ]

        axes[i, 0].plot(
            n,
            original,
            color="#2563EB",
            label="Original",
            linewidth=1.5,
        )

        axes[i, 0].plot(
            n,
            perturbed,
            color="#F97316",
            linestyle="--",
            linewidth=1.3,
            label="Perturbed",
        )

        axes[i, 0].set_title(
            f"r = {r}: {name}"
        )

        axes[i, 0].set_ylim(0, 1)
        axes[i, 0].set_ylabel("State x")
        axes[i, 0].legend(fontsize=8)

        axes[i, 1].semilogy(
            n,
            positive_values(errors),
            color="#7C3AED",
            label="Absolute difference",
        )

        axes[i, 1].axhline(
            0.01,
            color="black",
            linestyle="--",
            linewidth=0.8,
            label="Threshold = 0.01",
        )

        axes[i, 1].set_title(
            "Evolution of trajectory difference"
        )

        axes[i, 1].set_ylabel("Absolute error")
        axes[i, 1].legend(fontsize=8)

        for ax in axes[i]:
            ax.set_xlabel("Iteration n")
            ax.grid(alpha=0.2)

        for row in rows:
            records.append({
                "r": r,
                "regime": name,
                "x0": 0.3,
                "epsilon0": result["actual_epsilon0"],
                **row,
            })

    fig.tight_layout()

    fig.savefig(
        MATH_DIR / "sensitivity_trajectories.png",
        dpi=300,
        bbox_inches="tight",
    )

    plt.close(fig)

    with (
        RESULTS_DIR / "sensitivity_trajectories.csv"
    ).open("w", newline="", encoding="utf-8") as f:

        writer = csv.DictWriter(
            f,
            fieldnames=list(records[0].keys()),
        )

        writer.writeheader()
        writer.writerows(records)

    print("Saved: math/sensitivity_trajectories.png")


def generate_method_comparison():

    r = 3.9

    perturbations = [
        1e-3,
        1e-6,
        1e-9,
    ]

    fig, axes = plt.subplots(
        3, 2,
        figsize=(13, 10),
    )

    all_rows = []

    for i, epsilon in enumerate(perturbations):

        result = sensitivity_analysis(
            r=r,
            x0=0.3,
            epsilon0=epsilon,
            steps=60,
        )

        rows = result["samples"]

        n = [row["step"] for row in rows]

        direct = np.array([
            abs(row["direct_perturbation"])
            for row in rows
        ])

        nonlinear = np.array([
            abs(row["nonlinear_perturbation"])
            for row in rows
        ])

        linear = np.array([
            abs(row["linear_perturbation"])
            for row in rows
        ])

        bound = [
            row["global_bound"]
            for row in rows
        ]

        axes[i, 0].semilogy(
            n,
            positive_values(direct),
            color=COLORS["direct"],
            linewidth=2,
            label="Direct difference",
        )

        axes[i, 0].semilogy(
            n,
            positive_values(nonlinear),
            color=COLORS["nonlinear"],
            linestyle="--",
            label="Nonlinear recurrence",
        )

        axes[i, 0].semilogy(
            n,
            positive_values(linear),
            color=COLORS["linear"],
            linestyle=":",
            linewidth=2,
            label="Linear recurrence",
        )

        axes[i, 0].semilogy(
            n,
            positive_values(bound),
            color="gray",
            alpha=0.6,
            label="Global bound",
        )

        axes[i, 0].set_title(
            f"Initial perturbation = {epsilon:.0e}"
        )

        axes[i, 0].set_ylabel("Perturbation magnitude")

        nonlinear_error = [
            row["nonlinear_discrepancy"]
            for row in rows
        ]

        linear_error = [
            row["linear_discrepancy"]
            for row in rows
        ]

        axes[i, 1].semilogy(
            n,
            positive_values(nonlinear_error),
            color=COLORS["nonlinear"],
            label="Nonlinear discrepancy",
        )

        axes[i, 1].semilogy(
            n,
            positive_values(linear_error),
            color=COLORS["linear"],
            label="Linear approximation error",
        )

        axes[i, 1].set_title(
            "Discrepancy from direct iteration"
        )

        axes[i, 1].set_ylabel("Absolute discrepancy")

        for ax in axes[i]:
            ax.set_xlabel("Iteration n")
            ax.grid(alpha=0.25)
            ax.legend(fontsize=8)

        for row in rows:
            all_rows.append({
                "r": r,
                "x0": 0.3,
                "epsilon0": epsilon,
                **row,
            })

    fig.tight_layout()

    fig.savefig(
        MATH_DIR / "sensitivity_methods.png",
        dpi=300,
        bbox_inches="tight",
    )

    plt.close(fig)

    with (
        RESULTS_DIR / "sensitivity_methods.csv"
    ).open("w", newline="", encoding="utf-8") as f:

        writer = csv.DictWriter(
            f,
            fieldnames=list(all_rows[0].keys()),
        )

        writer.writeheader()
        writer.writerows(all_rows)

    print("Saved: math/sensitivity_methods.png")


def generate_linearization_error():

    r = 3.9
    x = 0.3

    perturbations = np.logspace(-8, -1, 100)

    observed_errors = []

    for epsilon in perturbations:

        exact = (
            logistic_map(x + epsilon, r)
            - logistic_map(x, r)
        )

        linear = (
            r * (1 - 2*x) * epsilon
        )

        observed_errors.append(abs(exact - linear))

    theoretical_errors = (
        r * perturbations**2
    )

    upper_bound = (
        4 * perturbations**2
    )

    fig, ax = plt.subplots(
        figsize=(8, 5),
    )

    ax.loglog(
        perturbations,
        theoretical_errors,
        color="#2563EB",
        linewidth=2,
        label=r"Exact residual $r\varepsilon^2$",
    )

    ax.loglog(
        perturbations,
        upper_bound,
        color="#16A34A",
        linestyle="--",
        label=r"Upper bound $4\varepsilon^2$",
    )

    ax.scatter(
        perturbations,
        positive_values(observed_errors),
        color="#DC2626",
        s=10,
        alpha=0.65,
        label="Floating-point estimate",
    )

    ax.set_xlabel(r"Initial perturbation $\varepsilon$")

    ax.set_ylabel("One-step linearization error")

    ax.set_title(
        "Quadratic Error of Linearization"
    )

    ax.grid(alpha=0.25)
    ax.legend(fontsize=9)

    fig.tight_layout()

    fig.savefig(
        MATH_DIR / "linearization_error.png",
        dpi=300,
        bbox_inches="tight",
    )

    plt.close(fig)

    with (
        RESULTS_DIR / "linearization_error.csv"
    ).open("w", newline="", encoding="utf-8") as f:

        writer = csv.writer(f)

        writer.writerow([
            "epsilon",
            "observed_error",
            "theoretical_error",
            "upper_bound",
        ])

        writer.writerows(zip(
            perturbations,
            observed_errors,
            theoretical_errors,
            upper_bound,
        ))

    print("Saved: math/linearization_error.png")


if __name__ == "__main__":

    print("PART II: SENSITIVITY EXPERIMENTS")
    print("=" * 50)

    generate_trajectory_comparison()
    generate_method_comparison()
    generate_linearization_error()

    print("=" * 50)
    print("All sensitivity experiments completed.")
