"""Analytical, numerical, and API contract tests for chaos control."""
import math
import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.math.control import (
    control_gain_sweep,
    control_stability_range,
    simulate_chaos_control,
    target_equilibrium,
)

client = TestClient(app)


# ===== Analytical Stability Bounds =====


def test_target_equilibrium_and_stability_interval():
    r = 3.9
    x_star = target_equilibrium(r, "nonzero")
    assert x_star == pytest.approx(1.0 - 1.0 / 3.9)

    bounds = control_stability_range(r, "nonzero")
    assert bounds["uncontrolled_multiplier"] == pytest.approx(2.0 - 3.9)
    assert bounds["uncontrolled_stable"] is False
    assert bounds["k_min"] == pytest.approx(0.9)
    assert bounds["k_max"] == pytest.approx(2.9)
    assert bounds["k_optimal_deadbeat"] == pytest.approx(1.9)


def test_zero_equilibrium_control_bounds():
    bounds = control_stability_range(3.9, "zero")
    assert bounds["x_star"] == 0.0
    assert bounds["k_min"] == pytest.approx(-4.9)
    assert bounds["k_max"] == pytest.approx(-2.9)
    assert bounds["k_optimal_deadbeat"] == pytest.approx(-3.9)


# ===== Feedback Simulation & Mode Comparison =====


def test_deadbeat_stabilization_in_chaotic_regime():
    sim = simulate_chaos_control(
        r=3.9,
        x0=0.3,
        k=1.9,
        steps=80,
        control_start=20,
        mode="local",
        activation_radius=0.15,
    )
    assert sim["controlled_multiplier"] == pytest.approx(0.0)
    assert sim["locally_stable_by_linearization"] is True
    assert sim["escaped_domain"] is False
    assert sim["first_engaged_step"] is not None
    assert sim["first_engaged_step"] >= 20
    assert sim["settling_step"] is not None
    assert sim["final_distance"] < 1e-12
    assert sim["samples"][-1]["x_controlled"] == pytest.approx(
        sim["x_star"], abs=1e-12
    )


def test_unstable_gain_fails_to_stabilize():
    sim = simulate_chaos_control(
        r=3.9,
        x0=0.3,
        k=0.3,  # outside (0.9, 2.9)
        steps=100,
        control_start=10,
        mode="local",
        activation_radius=0.15,
    )
    assert sim["locally_stable_by_linearization"] is False
    assert sim["settling_step"] is None
    assert sim["final_distance"] > 1e-3


def test_global_vs_local_domain_escape():
    # Far from x* ~ 0.7436, global linear feedback immediately exits [0, 1].
    global_sim = simulate_chaos_control(
        r=3.9,
        x0=0.05,
        k=1.9,
        steps=40,
        control_start=0,
        mode="global",
    )
    assert global_sim["escaped_domain"] is True
    assert global_sim["escape_step"] == 1

    # Local OGY-style activation waits for entry into |x_n - x*| < radius.
    local_sim = simulate_chaos_control(
        r=3.9,
        x0=0.05,
        k=1.9,
        steps=80,
        control_start=0,
        mode="local",
        activation_radius=0.15,
    )
    assert local_sim["escaped_domain"] is False
    assert local_sim["final_distance"] < 1e-10


def test_control_disabled_when_start_equals_steps():
    sim = simulate_chaos_control(r=3.9, x0=0.3, k=1.9, steps=25, control_start=25)
    assert sim["first_engaged_step"] is None
    assert sim["total_control_effort"] == 0.0
    for row in sim["samples"]:
        assert row["x_controlled"] == pytest.approx(row["x_uncontrolled"])


def test_gain_sweep_agrees_with_analytical_interval():
    sweep = control_gain_sweep(
        r=3.9,
        x0=0.3,
        k_min=0.5,
        k_max=3.3,
        k_count=29,
        steps=140,
        control_start=20,
        mode="local",
        activation_radius=0.15,
    )
    k_low, k_high = sweep["analytical_stability_interval"]
    for rec in sweep["records"]:
        if not (k_low < rec["k"] < k_high):
            assert rec["theoretically_stable"] is False
            assert rec["stabilized"] is False
        elif 1.2 <= rec["k"] <= 2.6:
            assert rec["theoretically_stable"] is True
            assert rec["stabilized"] is True


# ===== Validation & API Contract =====


@pytest.mark.parametrize(
    "kwargs",
    [
        {"r": 4.2},
        {"x0": -0.05},
        {"k": math.nan},
        {"steps": 0},
        {"steps": True},
        {"control_start": 90, "steps": 80},
        {"mode": "adaptive"},
        {"activation_radius": 0.0},
        {"target": "invalid"},
    ],
)
def test_control_validation(kwargs):
    with pytest.raises(ValueError):
        simulate_chaos_control(**kwargs)


def test_nonzero_target_rejected_for_r_le_1():
    with pytest.raises(ValueError):
        control_stability_range(r=0.8, target="nonzero")


def test_chaos_control_api():
    r_bounds = client.get(
        "/api/v1/control/stability-range", params={"r": 3.9, "target": "nonzero"}
    )
    assert r_bounds.status_code == 200
    assert r_bounds.json()["k_optimal_deadbeat"] == pytest.approx(1.9)

    r_sim = client.post(
        "/api/v1/control/simulate",
        json={
            "r": 3.9,
            "x0": 0.3,
            "k": 1.9,
            "steps": 60,
            "control_start": 15,
            "mode": "local",
            "activation_radius": 0.15,
        },
    )
    assert r_sim.status_code == 200
    sim_body = r_sim.json()
    assert len(sim_body["samples"]) == 61
    assert sim_body["final_distance"] < 1e-10

    r_sweep = client.post(
        "/api/v1/control/gain-sweep",
        json={"r": 3.9, "k_min": 0.5, "k_max": 3.2, "k_count": 10, "steps": 100},
    )
    assert r_sweep.status_code == 200
    assert len(r_sweep.json()["records"]) == 10

    assert client.get("/api/v1/control/stability-range?r=0.5&target=nonzero").status_code == 422
    assert client.post("/api/v1/control/simulate", json={"steps": 10, "control_start": 20}).status_code == 422
    assert client.post("/api/v1/control/gain-sweep", json={"k_min": 3.0, "k_max": 1.0}).status_code == 422
