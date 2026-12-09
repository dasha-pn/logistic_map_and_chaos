"""Analytical, numerical, and API contract tests for continuous vs. discrete models."""
import math
import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.math.continuous import (
    POPULATION_SCENARIOS,
    compare_continuous_discrete,
    continuous_logistic_exact,
    euler_logistic_trajectory,
    euler_to_logistic_params,
    population_scenario,
)

client = TestClient(app)


# ===== Analytical ODE & Euler Conjugation =====


def test_continuous_exact_boundary_and_initial_values():
    assert continuous_logistic_exact(0.0, 0.25, 1.5) == pytest.approx(0.25)
    assert continuous_logistic_exact(10.0, 0.0, 1.5) == 0.0
    assert continuous_logistic_exact(10.0, 1.0, 1.5) == 1.0


def test_continuous_exact_satisfies_ode_and_monotonicity():
    a = 1.7
    x0 = 0.15
    h = 1e-7
    ts = [0.2, 0.8, 1.5, 3.0]
    vals = [continuous_logistic_exact(t, x0, a) for t in ts]

    assert vals == sorted(vals)
    assert all(0.0 < v < 1.0 for v in vals)

    for t, x_t in zip(ts, vals):
        deriv_num = (
            continuous_logistic_exact(t + h, x0, a)
            - continuous_logistic_exact(t - h, x0, a)
        ) / (2.0 * h)
        assert deriv_num == pytest.approx(a * x_t * (1.0 - x_t), abs=1e-9)


@pytest.mark.parametrize(
    "ha, expected_regime, invariant",
    [
        (0.5, "monotone_convergence", True),
        (1.0, "superstable_fixed_point", True),
        (1.5, "damped_oscillations", True),
        (2.0, "first_period_doubling_threshold", True),
        (2.2, "period_2_cycle", True),
        (2.5, "higher_period_doubling_cascade", True),
        (2.9, "chaotic_or_periodic_window_in_invariant_domain", True),
        (3.1, "domain_escape_blowup", False),
    ],
)
def test_euler_regime_classification(ha, expected_regime, invariant):
    a = 2.0
    h = ha / a
    mapping = euler_to_logistic_params(h=h, a=a, y0=0.4)
    assert mapping["r_eff"] == pytest.approx(1.0 + ha)
    assert mapping["regime"] == expected_regime
    assert mapping["canonical_domain_invariant"] is invariant
    if invariant:
        assert mapping["y_upper_bound"] == pytest.approx((1.0 + ha) / ha)
        assert 0.0 <= mapping["x0_eff"] <= 1.0
    else:
        assert mapping["y_upper_bound"] is None


def test_exact_conjugation_between_euler_and_canonical_logistic():
    # Contracting regime (r_eff = 2.5): rounding differences damp out to machine precision.
    res_stable = compare_continuous_discrete(x0=0.23, a=1.5, h=1.0, steps=35)
    assert res_stable["escaped"] is False
    assert res_stable["conjugation_max_discrepancy"] is not None
    assert res_stable["conjugation_max_discrepancy"] < 1e-14

    # Chaotic regime (r_eff = 3.73): initial ~1e-16 float64 operation-order difference
    # amplifies by ~exp(35 * lambda) ~ 1e5 over 35 steps.
    res_chaotic = compare_continuous_discrete(x0=0.23, a=1.3, h=2.1, steps=35)
    assert res_chaotic["escaped"] is False
    assert res_chaotic["conjugation_max_discrepancy"] is not None
    assert res_chaotic["conjugation_max_discrepancy"] < 1e-8


def test_euler_overshoot_and_escape():
    damped = euler_logistic_trajectory(y0=0.2, a=1.0, h=1.5, steps=25)
    assert damped["escaped"] is False
    assert damped["overshoot_carrying_capacity"] is True
    assert damped["states"][-1] == pytest.approx(1.0, abs=1e-4)

    blowup = euler_logistic_trajectory(y0=0.5, a=1.0, h=3.5, steps=10)
    assert blowup["escaped"] is True
    assert blowup["escaped_step"] == 2
    assert blowup["steps_computed"] == 2


def test_euler_first_order_global_convergence():
    t_end = 4.0
    x0 = 0.2
    a = 1.0
    err_coarse = compare_continuous_discrete(
        x0=x0, a=a, h=t_end / 100, steps=100
    )["final_discretization_error"]
    err_fine = compare_continuous_discrete(
        x0=x0, a=a, h=t_end / 200, steps=200
    )["final_discretization_error"]

    ratio = err_coarse / err_fine
    assert ratio == pytest.approx(2.0, rel=0.05)


def test_population_scenarios():
    ext = population_scenario("extinction", steps=60)
    assert ext["equilibrium"] == 0.0
    assert ext["trajectory"][-1]["population"] < 1e-8

    cap = population_scenario("carrying_capacity", steps=60)
    assert cap["equilibrium"] == pytest.approx(1.0 - 1.0 / cap["r"])
    assert cap["trajectory"][-1]["population"] == pytest.approx(
        cap["equilibrium"], abs=1e-6
    )


# ===== Validation & API Contract =====


@pytest.mark.parametrize(
    "kwargs",
    [
        {"x0": -0.1},
        {"x0": 1.1},
        {"a": 0.0},
        {"a": -1.0},
        {"h": 0.0},
        {"h": math.nan},
        {"steps": 0},
        {"steps": True},
    ],
)
def test_continuous_discrete_validation(kwargs):
    with pytest.raises(ValueError):
        compare_continuous_discrete(**kwargs)


def test_continuous_and_scenarios_api():
    r_map = client.get("/api/v1/euler-mapping", params={"h": 1.45, "a": 2.0, "y0": 0.3})
    assert r_map.status_code == 200
    assert r_map.json()["r_eff"] == pytest.approx(3.9)

    r_cmp = client.post(
        "/api/v1/continuous-vs-discrete",
        json={"x0": 0.2, "a": 1.0, "h": 0.25, "steps": 20},
    )
    assert r_cmp.status_code == 200
    body = r_cmp.json()
    assert len(body["samples"]) == 21
    assert body["conjugation_max_discrepancy"] < 1e-14

    r_list = client.get("/api/v1/scenarios")
    assert r_list.status_code == 200
    assert len(r_list.json()["scenarios"]) == len(POPULATION_SCENARIOS)

    r_scen = client.post(
        "/api/v1/population-scenario",
        json={"scenario": "two_year_cycle", "steps": 30},
    )
    assert r_scen.status_code == 200
    assert len(r_scen.json()["trajectory"]) == 31

    assert client.post("/api/v1/continuous-vs-discrete", json={"h": 0}).status_code == 422
    assert client.post("/api/v1/population-scenario", json={"scenario": "unknown"}).status_code == 422
