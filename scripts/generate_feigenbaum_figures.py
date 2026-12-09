"""Reproducible Feigenbaum universality experiments for Part III (Block B).

Run from the repository root: python scripts/generate_feigenbaum_figures.py
"""
from __future__ import annotations

import csv
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.math.feigenbaum import (
    FEIGENBAUM_DELTA,
    feigenbaum_bifurcation_cascade,
    feigenbaum_superstable_cascade,
)

MATH_DIR = ROOT / "math"
RESULTS_DIR = ROOT / "research_results"

MATH_DIR.mkdir(exist_ok=True)
RESULTS_DIR.mkdir(exist_ok=True)


def _save_csv(filename: str, rows: list[dict]) -> None:
    with (RESULTS_DIR / filename).open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    print(f"Saved: research_results/{filename}")


def generate_feigenbaum_figures() -> None:
    """Compute bifurcation and superstable cascades and plot convergence to delta."""
    bif_data = feigenbaum_bifurcation_cascade(max_doublings=6)
    sup_data = feigenbaum_superstable_cascade(max_k=8)

    _save_csv("feigenbaum_cascade.csv", bif_data["thresholds"])
    _save_csv("feigenbaum_bifurcation_ratios.csv", bif_data["ratios"])
    _save_csv("feigenbaum_superstable.csv", sup_data["superstable_points"])
    _save_csv("feigenbaum_superstable_ratios.csv", sup_data["ratios"])

    bif_k = [row["k"] for row in bif_data["ratios"]]
    bif_delta = [row["delta_k"] for row in bif_data["ratios"]]
    bif_err = [row["absolute_error"] for row in bif_data["ratios"]]

    sup_k = [row["k"] for row in sup_data["ratios"]]
    sup_delta = [row["delta_k"] for row in sup_data["ratios"]]
    sup_err = [row["absolute_error"] for row in sup_data["ratios"]]
    sup_roundoff = [row["float64_roundoff_bound"] for row in sup_data["ratios"]]

    fig, axes = plt.subplots(1, 2, figsize=(13, 5))

    # Left panel: Convergence of ratios delta_k to universal Feigenbaum delta.
    axes[0].axhline(
        FEIGENBAUM_DELTA,
        color="black",
        linestyle="--",
        linewidth=1.3,
        label=rf"Universal $\delta \approx {FEIGENBAUM_DELTA:.6f}$",
    )
    axes[0].plot(
        bif_k,
        bif_delta,
        color="#2563EB",
        marker="o",
        linewidth=1.8,
        label=r"Bifurcation thresholds $r_k$",
    )
    axes[0].plot(
        sup_k,
        sup_delta,
        color="#16A34A",
        marker="s",
        linestyle="-.",
        linewidth=1.8,
        label=r"Superstable points $\tilde{r}_k$",
    )
    axes[0].set_xlabel("Doubling index k")
    axes[0].set_ylabel(r"Estimated ratio $\delta_k$")
    axes[0].set_title(r"Convergence of Period-Doubling Ratios to $\delta$")
    axes[0].set_xticks(sup_k)
    axes[0].grid(alpha=0.25)
    axes[0].legend(fontsize=8.5, loc="lower right")

    # Right panel: Error decay and float64 conditioning floor.
    axes[1].semilogy(
        bif_k,
        bif_err,
        color="#2563EB",
        marker="o",
        linewidth=1.8,
        label=r"$|\delta_k - \delta|$ (bifurcation)",
    )
    axes[1].semilogy(
        sup_k,
        sup_err,
        color="#16A34A",
        marker="s",
        linewidth=1.8,
        label=r"$|\tilde{\delta}_k - \delta|$ (superstable)",
    )
    axes[1].semilogy(
        sup_k,
        sup_roundoff,
        color="#DC2626",
        linestyle=":",
        linewidth=1.6,
        label=r"float64 cancellation bound $\propto \varepsilon_{\mathrm{mach}}/\Delta\tilde{r}_k$",
    )
    axes[1].set_xlabel("Doubling index k")
    axes[1].set_ylabel(r"Absolute error $|\delta_k - \delta|$")
    axes[1].set_title("Asymptotic Scaling Error vs. Floating-Point Precision")
    axes[1].set_xticks(sup_k)
    axes[1].grid(alpha=0.25)
    axes[1].legend(fontsize=8, loc="lower left")

    fig.tight_layout()
    fig.savefig(
        MATH_DIR / "feigenbaum_convergence.png",
        dpi=300,
        bbox_inches="tight",
    )
    plt.close(fig)
    print("Saved: math/feigenbaum_convergence.png")


if __name__ == "__main__":
    print("PART III (BLOCK B): FEIGENBAUM UNIVERSALITY EXPERIMENTS")
    print("=" * 60)
    generate_feigenbaum_figures()
    print("=" * 60)
    print("Block B figures and CSV tables generated successfully.")
