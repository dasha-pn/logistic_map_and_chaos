"""Reproducible continuous vs. discrete experiments for Part III (Block A).

Run from the repository root: python scripts/generate_continuous_figures.py
"""
from __future__ import annotations

import csv
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.math.continuous import (
    POPULATION_SCENARIOS,
    compare_continuous_discrete,
    continuous_logistic_exact,
    population_scenario,
)

MATH_DIR = ROOT / "math"
RESULTS_DIR = ROOT / "research_results"

MATH_DIR.mkdir(exist_ok=True)
RESULTS_DIR.mkdir(exist_ok=True)


def generate_continuous_vs_discrete() -> None:
    """Compare analytical ODE trajectories with explicit Euler discretizations."""
    x0 = 0.2
    a = 1.0
    t_max = 18.0
    step_sizes = [
        (0.2, "#2563EB", "o", "h = 0.2 (r_eff = 1.2, monotone)"),
        (1.5, "#16A34A", "s", "h = 1.5 (r_eff = 2.5, damped)"),
        (2.2, "#F97316", "^", "h = 2.2 (r_eff = 3.2, period-2)"),
        (2.9, "#DC2626", "d", "h = 2.9 (r_eff = 3.9, chaotic)"),
    ]

    fig, axes = plt.subplots(1, 2, figsize=(13, 5))

    # Smooth reference ODE trajectory.
    t_dense = np.linspace(0.0, t_max, 400)
    x_dense = [continuous_logistic_exact(float(t), x0=x0, a=a) for t in t_dense]
    axes[0].plot(
        t_dense,
        x_dense,
        color="black",
        linewidth=2.2,
        label="Exact ODE x(t)",
        zorder=5,
    )
    axes[0].axhline(
        1.0,
        color="#64748B",
        linestyle=":",
        linewidth=1.0,
        label="Carrying capacity K = 1",
    )

    summary_rows: list[dict] = []

    for h, color, marker, label in step_sizes:
        steps = int(round(t_max / h))
        res = compare_continuous_discrete(x0=x0, a=a, h=h, steps=steps)

        times = [row["t"] for row in res["samples"] if row["euler"] is not None]
        euler_vals = [row["euler"] for row in res["samples"] if row["euler"] is not None]
        errors = [
            max(row["absolute_error"], 1e-16)
            for row in res["samples"]
            if row["absolute_error"] is not None and row["step"] > 0
        ]
        err_times = [
            row["t"]
            for row in res["samples"]
            if row["absolute_error"] is not None and row["step"] > 0
        ]

        axes[0].plot(
            times,
            euler_vals,
            color=color,
            marker=marker,
            markersize=4,
            linewidth=1.2,
            alpha=0.85,
            label=label,
        )

        axes[1].semilogy(
            err_times,
            errors,
            color=color,
            marker=marker,
            markersize=4,
            linewidth=1.3,
            label=f"h = {h} (r_eff = {res['r_eff']:.1f})",
        )

        summary_rows.append({
            "x0": x0,
            "a": a,
            "h": h,
            "steps": steps,
            "r_eff": res["r_eff"],
            "regime": res["regime"],
            "escaped": res["escaped"],
            "overshoot_carrying_capacity": res["overshoot_carrying_capacity"],
            "max_discretization_error": res["max_discretization_error"],
            "final_discretization_error": res["final_discretization_error"],
            "conjugation_max_discrepancy": res["conjugation_max_discrepancy"],
        })

    axes[0].set_xlabel("Time t")
    axes[0].set_ylabel("Normalized population x(t) / y_n")
    axes[0].set_title("Continuous ODE vs. Explicit Euler Scheme")
    axes[0].set_xlim(0.0, t_max)
    axes[0].set_ylim(0.0, 1.45)
    axes[0].grid(alpha=0.25)
    axes[0].legend(fontsize=8, loc="upper left")

    axes[1].set_xlabel("Time t_n = n h")
    axes[1].set_ylabel("Absolute error |y_n - x(t_n)|")
    axes[1].set_title("Discretization Error Evolution")
    axes[1].set_xlim(0.0, t_max)
    axes[1].grid(alpha=0.25)
    axes[1].legend(fontsize=8, loc="lower right")

    fig.tight_layout()
    fig.savefig(
        MATH_DIR / "continuous_vs_discrete.png",
        dpi=300,
        bbox_inches="tight",
    )
    plt.close(fig)

    with (RESULTS_DIR / "continuous_discrete_comparison.csv").open(
        "w", newline="", encoding="utf-8"
    ) as f:
        writer = csv.DictWriter(f, fieldnames=list(summary_rows[0].keys()))
        writer.writeheader()
        writer.writerows(summary_rows)

    # First-order global convergence test at fixed T = 5.0.
    t_target = 5.0
    x_exact_t = continuous_logistic_exact(t=t_target, x0=x0, a=a)
    convergence_rows = []
    for steps in [10, 25, 50, 100, 250, 500, 1000]:
        h_val = t_target / steps
        res = compare_continuous_discrete(x0=x0, a=a, h=h_val, steps=steps)
        final_y = res["samples"][-1]["euler"]
        err = abs(final_y - x_exact_t)
        convergence_rows.append({
            "T": t_target,
            "steps": steps,
            "h": h_val,
            "exact_x_T": x_exact_t,
            "euler_y_N": final_y,
            "global_error": err,
            "error_over_h": err / h_val,
        })

    with (RESULTS_DIR / "euler_order_convergence.csv").open(
        "w", newline="", encoding="utf-8"
    ) as f:
        writer = csv.DictWriter(f, fieldnames=list(convergence_rows[0].keys()))
        writer.writeheader()
        writer.writerows(convergence_rows)

    print("Saved: math/continuous_vs_discrete.png")
    print("Saved: research_results/continuous_discrete_comparison.csv")
    print("Saved: research_results/euler_order_convergence.csv")


def generate_population_scenarios() -> None:
    """Plot biologically interpreted discrete population dynamics scenarios."""
    selected = [
        ("extinction", "#64748B"),
        ("damped_overshoot", "#2563EB"),
        ("two_year_cycle", "#16A34A"),
        ("chaotic_outbreaks", "#DC2626"),
    ]

    fig, axes = plt.subplots(2, 2, figsize=(13, 8))
    all_rows: list[dict] = []

    for ax, (key, color) in zip(axes.ravel(), selected):
        data = population_scenario(scenario=key)
        gens = [row["generation"] for row in data["trajectory"]]
        pops = [row["population"] for row in data["trajectory"]]

        ax.plot(
            gens,
            pops,
            color=color,
            marker="o",
            markersize=3.5,
            linewidth=1.4,
            label=f"r = {data['r']}",
        )
        ax.axhline(
            data["equilibrium"],
            color="black",
            linestyle="--",
            linewidth=0.9,
            label=f"Equilibrium x* = {data['equilibrium']:.3f}",
        )
        ax.set_title(f"{data['name']} (r = {data['r']})")
        ax.set_xlabel("Generation n")
        ax.set_ylabel("Normalized population x_n")
        ax.set_ylim(-0.03, 1.03)
        ax.grid(alpha=0.25)
        ax.legend(fontsize=8, loc="upper right")

    for key in POPULATION_SCENARIOS:
        data = population_scenario(scenario=key)
        for row in data["trajectory"]:
            all_rows.append({
                "scenario": key,
                "r": data["r"],
                "equilibrium": data["equilibrium"],
                "generation": row["generation"],
                "population": row["population"],
            })

    fig.tight_layout()
    fig.savefig(
        MATH_DIR / "population_scenarios.png",
        dpi=300,
        bbox_inches="tight",
    )
    plt.close(fig)

    with (RESULTS_DIR / "population_scenarios.csv").open(
        "w", newline="", encoding="utf-8"
    ) as f:
        writer = csv.DictWriter(f, fieldnames=list(all_rows[0].keys()))
        writer.writeheader()
        writer.writerows(all_rows)

    print("Saved: math/population_scenarios.png")
    print("Saved: research_results/population_scenarios.csv")


if __name__ == "__main__":
    print("PART III (BLOCK A): CONTINUOUS VS. DISCRETE EXPERIMENTS")
    print("=" * 60)
    generate_continuous_vs_discrete()
    generate_population_scenarios()
    print("=" * 60)
    print("Block A figures and CSV tables generated successfully.")
