"""Reproducible chaos control experiments for Part III (Block C).

Run from the repository root: python scripts/generate_control_figures.py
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

from app.math.control import (
    control_gain_sweep,
    control_stability_range,
    simulate_chaos_control,
)

MATH_DIR = ROOT / "math"
RESULTS_DIR = ROOT / "research_results"

MATH_DIR.mkdir(exist_ok=True)
RESULTS_DIR.mkdir(exist_ok=True)


def generate_control_trajectory_figure() -> None:
    """Demonstrate feedback stabilization at the shared benchmark r = 3.9, x0 = 0.3."""
    r = 3.9
    x0 = 0.3
    k_opt = 1.9
    control_start = 20
    radius = 0.15
    steps = 70

    local_sim = simulate_chaos_control(
        r=r,
        x0=x0,
        k=k_opt,
        steps=steps,
        control_start=control_start,
        mode="local",
        activation_radius=radius,
    )
    global_sim = simulate_chaos_control(
        r=r,
        x0=x0,
        k=k_opt,
        steps=steps,
        control_start=control_start,
        mode="global",
    )

    x_star = local_sim["x_star"]
    samples = local_sim["samples"]

    n = [row["step"] for row in samples]
    x_unctrl = [row["x_uncontrolled"] for row in samples]
    x_ctrl = [row["x_controlled"] for row in samples]
    dist = [max(row["distance_to_target"], 1e-16) for row in samples]
    effort = [max(abs(row["control_input"]), 1e-16) for row in samples]

    fig, axes = plt.subplots(1, 2, figsize=(13, 5))

    # Left panel: Controlled vs. uncontrolled orbit.
    axes[0].axhspan(
        x_star - radius,
        x_star + radius,
        color="#16A34A",
        alpha=0.10,
        label=rf"Activation band $|x - x^*| < {radius}$",
    )
    axes[0].axhline(
        x_star,
        color="black",
        linestyle="--",
        linewidth=1.1,
        label=rf"Target equilibrium $x^* \approx {x_star:.4f}$",
    )
    axes[0].axvline(
        control_start,
        color="#64748B",
        linestyle=":",
        linewidth=1.3,
        label=f"Control enabled (n = {control_start})",
    )
    axes[0].plot(
        n,
        x_unctrl,
        color="#DC2626",
        linestyle="--",
        alpha=0.65,
        linewidth=1.2,
        label="Uncontrolled trajectory",
    )
    axes[0].plot(
        n,
        x_ctrl,
        color="#2563EB",
        marker="o",
        markersize=3.5,
        linewidth=1.7,
        label=f"Controlled trajectory (k = {k_opt})",
    )
    axes[0].set_xlabel("Iteration n")
    axes[0].set_ylabel("State x_n")
    axes[0].set_title("Stabilization of Unstable Equilibrium (r = 3.9, x0 = 0.3)")
    axes[0].set_xlim(0, steps)
    axes[0].set_ylim(0.0, 1.02)
    axes[0].grid(alpha=0.25)
    axes[0].legend(fontsize=8, loc="lower left")

    # Right panel: Tracking error and control effort decay.
    axes[1].semilogy(
        n,
        dist,
        color="#2563EB",
        linewidth=1.8,
        label=r"Tracking error $|x_n - x^*|$",
    )
    axes[1].semilogy(
        n,
        effort,
        color="#F97316",
        linestyle="--",
        linewidth=1.5,
        label=r"Control input $|u_n|$",
    )
    axes[1].axvline(
        control_start,
        color="#64748B",
        linestyle=":",
        linewidth=1.3,
        label=f"Control enabled (n = {control_start})",
    )
    if local_sim["first_engaged_step"] is not None:
        axes[1].axvline(
            local_sim["first_engaged_step"],
            color="#16A34A",
            linestyle="-.",
            linewidth=1.2,
            label=f"First capture (n = {local_sim['first_engaged_step']})",
        )
    axes[1].set_xlabel("Iteration n")
    axes[1].set_ylabel("Magnitude (log scale)")
    axes[1].set_title("Exponential Convergence and Control Effort Decay")
    axes[1].set_xlim(0, steps)
    axes[1].grid(alpha=0.25)
    axes[1].legend(fontsize=8, loc="upper right")

    fig.tight_layout()
    fig.savefig(
        MATH_DIR / "chaos_control_trajectory.png",
        dpi=300,
        bbox_inches="tight",
    )
    plt.close(fig)

    # Export detailed trajectory comparison CSV.
    rows = []
    for row_loc, row_glob in zip(local_sim["samples"], global_sim["samples"]):
        rows.append({
            "step": row_loc["step"],
            "x_uncontrolled": row_loc["x_uncontrolled"],
            "x_local_controlled": row_loc["x_controlled"],
            "local_control_input": row_loc["control_input"],
            "local_engaged": row_loc["control_engaged"],
            "local_distance": row_loc["distance_to_target"],
            "x_global_controlled": row_glob["x_controlled"],
            "global_escaped": global_sim["escaped_domain"],
            "global_escape_step": global_sim["escape_step"],
        })

    with (RESULTS_DIR / "chaos_control_trajectory.csv").open(
        "w", newline="", encoding="utf-8"
    ) as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    print("Saved: math/chaos_control_trajectory.png")
    print("Saved: research_results/chaos_control_trajectory.csv")


def generate_control_stability_figure() -> None:
    """Sweep feedback gain k and compare analytical stability bounds with simulations."""
    r = 3.9
    x0 = 0.3
    bounds = control_stability_range(r=r, target="nonzero")
    sweep = control_gain_sweep(
        r=r,
        x0=x0,
        k_min=0.4,
        k_max=3.4,
        k_count=61,
        steps=140,
        control_start=20,
        mode="local",
        activation_radius=0.15,
    )

    records = sweep["records"]
    k_vals = [row["k"] for row in records]
    abs_mult = [row["abs_multiplier"] for row in records]

    stab_k = [row["k"] for row in records if row["stabilized"] and row["settling_step"] is not None]
    stab_steps = [row["settling_step"] for row in records if row["stabilized"] and row["settling_step"] is not None]

    k_min, k_max = bounds["stability_interval"]
    k_opt = bounds["k_optimal_deadbeat"]

    fig, axes = plt.subplots(1, 2, figsize=(13, 5))

    # Left panel: Controlled multiplier modulus vs gain k.
    axes[0].axvspan(
        k_min,
        k_max,
        color="#16A34A",
        alpha=0.12,
        label=rf"Stable region $k \in ({k_min:.1f}, {k_max:.1f})$",
    )
    axes[0].plot(
        k_vals,
        abs_mult,
        color="#2563EB",
        linewidth=2.0,
        label=r"$|\mu_{\mathrm{ctrl}}(k)| = |2 - r + k|$",
    )
    axes[0].axhline(
        1.0,
        color="#DC2626",
        linestyle="--",
        linewidth=1.2,
        label=r"Stability threshold $|\mu_{\mathrm{ctrl}}| = 1$",
    )
    axes[0].axvline(
        k_opt,
        color="black",
        linestyle=":",
        linewidth=1.2,
        label=rf"Deadbeat gain $k_{{\mathrm{{opt}}}} = {k_opt:.1f}$",
    )
    axes[0].set_xlabel("Feedback gain k")
    axes[0].set_ylabel(r"Controlled multiplier $|\mu_{\mathrm{ctrl}}|$")
    axes[0].set_title("Analytical Stability Interval for Feedback Gain k")
    axes[0].set_xlim(0.4, 3.4)
    axes[0].set_ylim(0.0, 1.7)
    axes[0].grid(alpha=0.25)
    axes[0].legend(fontsize=8, loc="upper center")

    # Right panel: Empirical settling time across stabilized gains.
    axes[1].axvspan(
        k_min,
        k_max,
        color="#16A34A",
        alpha=0.12,
        label="Analytical stability interval",
    )
    axes[1].axvline(
        k_opt,
        color="black",
        linestyle=":",
        linewidth=1.2,
        label=rf"Deadbeat gain $k_{{\mathrm{{opt}}}} = {k_opt:.1f}$",
    )
    axes[1].plot(
        stab_k,
        stab_steps,
        color="#7C3AED",
        marker="o",
        markersize=4,
        linewidth=1.6,
        label=r"Settling iteration ($|x_n - x^*| < 10^{-4}$)",
    )
    axes[1].set_xlabel("Feedback gain k")
    axes[1].set_ylabel("Settling iteration n")
    axes[1].set_title("Empirical Convergence Speed vs. Feedback Gain k")
    axes[1].set_xlim(0.4, 3.4)
    axes[1].grid(alpha=0.25)
    axes[1].legend(fontsize=8, loc="upper center")

    fig.tight_layout()
    fig.savefig(
        MATH_DIR / "chaos_control_stability.png",
        dpi=300,
        bbox_inches="tight",
    )
    plt.close(fig)

    with (RESULTS_DIR / "chaos_control_gain_sweep.csv").open(
        "w", newline="", encoding="utf-8"
    ) as f:
        writer = csv.DictWriter(f, fieldnames=list(records[0].keys()))
        writer.writeheader()
        writer.writerows(records)

    print("Saved: math/chaos_control_stability.png")
    print("Saved: research_results/chaos_control_gain_sweep.csv")


if __name__ == "__main__":
    print("PART III (BLOCK C): CHAOS CONTROL EXPERIMENTS")
    print("=" * 60)
    generate_control_trajectory_figure()
    generate_control_stability_figure()
    print("=" * 60)
    print("Block C figures and CSV tables generated successfully.")
