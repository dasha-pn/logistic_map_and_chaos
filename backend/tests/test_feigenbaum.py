"""Numerical and API contract tests for Feigenbaum universality."""
import math
import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.math.cycles import iterate_with_multiplier
from app.math.feigenbaum import (
    ACCUMULATION_POINT_R,
    FEIGENBAUM_DELTA,
    feigenbaum_bifurcation_cascade,
    feigenbaum_superstable_cascade,
    superstable_threshold,
)

client = TestClient(app)


# ===== Bifurcation & Superstable Cascades =====


def test_bifurcation_cascade_monotonicity_and_delta_convergence():
    data = feigenbaum_bifurcation_cascade(max_doublings=6)
    thresholds = data["thresholds"]
    ratios = data["ratios"]

    assert len(thresholds) == 7
    r_vals = [row["r"] for row in thresholds]
    assert r_vals == sorted(r_vals)
    assert r_vals[0] == 3.0
    assert r_vals[1] == pytest.approx(1.0 + math.sqrt(6.0))
    assert all(r < ACCUMULATION_POINT_R for r in r_vals)
    assert all(row["residual"] < 1e-7 for row in thresholds)

    # Ratio delta_k converges toward universal Feigenbaum delta ~ 4.6692016.
    assert ratios[-1]["delta_k"] == pytest.approx(FEIGENBAUM_DELTA, abs=2e-3)
    assert ratios[-1]["estimated_r_infinity"] == pytest.approx(
        ACCUMULATION_POINT_R, abs=1e-5
    )


def test_superstable_analytic_and_numerical_orbits():
    s0 = superstable_threshold(0, (1.5, 2.5))
    s1 = superstable_threshold(1, (3.1, 3.3))
    assert s0["r"] == 2.0
    assert s1["r"] == pytest.approx(1.0 + math.sqrt(5.0))

    cascade = feigenbaum_superstable_cascade(max_k=7)
    points = cascade["superstable_points"]
    assert len(points) == 8

    for row in points:
        period = row["period"]
        r_val = row["r"]
        y, mult = iterate_with_multiplier(0.5, r_val, period)
        assert y == pytest.approx(0.5, abs=1e-12)
        assert mult == pytest.approx(0.0, abs=1e-11)

    # Best pre-roundoff ratio resolves delta to ~1e-4 accuracy.
    best_error = min(row["absolute_error"] for row in cascade["ratios"])
    assert best_error < 1e-4


def test_superstable_roundoff_bound_grows_as_intervals_shrink():
    cascade = feigenbaum_superstable_cascade(max_k=8)
    bounds = [row["float64_roundoff_bound"] for row in cascade["ratios"]]
    widths = [row["interval_width"] for row in cascade["ratios"]]

    assert all(widths[i + 1] < widths[i] for i in range(len(widths) - 1))
    assert all(bounds[i + 1] > bounds[i] for i in range(len(bounds) - 1))


# ===== Validation & API Contract =====


@pytest.mark.parametrize("bad_doublings", [1, 8, True, 3.5])
def test_bifurcation_cascade_validation(bad_doublings):
    with pytest.raises(ValueError):
        feigenbaum_bifurcation_cascade(max_doublings=bad_doublings)


@pytest.mark.parametrize("bad_k", [1, 10, False, 2.5])
def test_superstable_cascade_validation(bad_k):
    with pytest.raises(ValueError):
        feigenbaum_superstable_cascade(max_k=bad_k)


def test_feigenbaum_api():
    r_bif = client.get("/api/v1/feigenbaum/bifurcation", params={"max_doublings": 5})
    assert r_bif.status_code == 200
    bif_body = r_bif.json()
    assert len(bif_body["thresholds"]) == 6
    assert len(bif_body["ratios"]) == 4

    r_sup = client.get("/api/v1/feigenbaum/superstable", params={"max_k": 7})
    assert r_sup.status_code == 200
    sup_body = r_sup.json()
    assert len(sup_body["superstable_points"]) == 8
    assert sup_body["reference_delta"] == pytest.approx(FEIGENBAUM_DELTA)

    assert client.get("/api/v1/feigenbaum/bifurcation?max_doublings=1").status_code == 422
    assert client.get("/api/v1/feigenbaum/superstable?max_k=10").status_code == 422
