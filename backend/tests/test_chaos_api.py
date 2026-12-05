"""Integration tests for chaos API endpoints."""

import math

import pytest
from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)
BASE_URL = "/api/v1/chaos"


def test_lyapunov_stable_fixed_point():
    response = client.post(
        f"{BASE_URL}/lyapunov",
        json={"r": 2.5},
    )

    assert response.status_code == 200

    data = response.json()
    assert data["lyapunov_exponent"] == pytest.approx(
        math.log(0.5), abs=1e-6
    )


def test_lyapunov_r_equals_four():
    response = client.post(
        f"{BASE_URL}/lyapunov",
        json={
            "r": 4.0,
            "x0": 0.3,
            "iterations": 50000,
        },
    )

    assert response.status_code == 200

    assert response.json()["lyapunov_exponent"] == pytest.approx(
        math.log(2), abs=0.005
    )


def test_critical_derivative():
    response = client.post(
        f"{BASE_URL}/lyapunov",
        json={
            "r": 4.0,
            "x0": 0.5,
            "transient": 0,
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["lyapunov_exponent"] is None
    assert data["critical_derivative_encountered"] is True


def test_lyapunov_spectrum():
    response = client.post(
        f"{BASE_URL}/lyapunov-spectrum",
        json={
            "r_min": 2.5,
            "r_max": 4.0,
            "r_count": 20,
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert len(data["r_values"]) == 20
    assert len(data["lyapunov_values"]) == 20


@pytest.mark.parametrize("r", [-1, 4.1, 5])
def test_invalid_r(r):
    response = client.post(
        f"{BASE_URL}/lyapunov",
        json={"r": r},
    )

    assert response.status_code == 422


def test_invalid_spectrum_range():
    response = client.post(
        f"{BASE_URL}/lyapunov-spectrum",
        json={"r_min": 4.0, "r_max": 2.5},
    )

    assert response.status_code == 422


def test_sensitivity():
    response = client.post(
        f"{BASE_URL}/sensitivity",
        json={
            "r": 3.9,
            "x0": 0.3,
            "epsilon0": 1e-6,
            "steps": 40,
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["first_threshold_crossing"] == 17
    assert data["max_bound_violation"] == pytest.approx(0)


def test_predictability_chaotic():
    response = client.post(
        f"{BASE_URL}/predictability",
        json={"r": 3.9},
    )

    assert response.status_code == 200

    data = response.json()

    assert data["lyapunov_exponent"] > 0
    assert data["theoretical_horizon"] is not None
    assert data["observed_horizon"] == 17


def test_predictability_stable():
    response = client.post(
        f"{BASE_URL}/predictability",
        json={"r": 2.5},
    )

    assert response.status_code == 200

    data = response.json()

    assert data["lyapunov_exponent"] < 0
    assert data["theoretical_horizon"] is None
    assert data["observed_horizon"] is None


def test_invalid_perturbed_initial_condition():
    response = client.post(
        f"{BASE_URL}/sensitivity",
        json={
            "x0": 0.99,
            "epsilon0": 0.1,
        },
    )

    assert response.status_code == 422