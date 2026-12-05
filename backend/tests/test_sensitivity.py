
import math

import pytest

from app.math.logistic import logistic_map
from app.math.sensitivity import sensitivity_analysis


@pytest.mark.parametrize("r", [0.5, 2.5, 3.2, 3.9, 4.0])
def test_exact_perturbation_recurrence(r):

    result = sensitivity_analysis(
        r=r,
        epsilon0=1e-6,
        steps=10,
    )

    for row in result["samples"]:

        assert row["direct_perturbation"] == pytest.approx(
            row["nonlinear_perturbation"],
            abs=1e-10,
        )


@pytest.mark.parametrize("r", [0.5, 2.5, 3.9, 4.0])
def test_global_error_bound(r):

    result = sensitivity_analysis(
        r=r,
        epsilon0=1e-6,
        steps=60,
    )

    for row in result["samples"]:

        assert (
            row["absolute_difference"]
            <= row["global_bound"] + 1e-12
        )


def test_global_contraction():

    result = sensitivity_analysis(
        r=0.5,
        epsilon0=1e-4,
        steps=20,
    )

    first = result["samples"][0]
    last = result["samples"][-1]

    assert (
        last["absolute_difference"]
        < first["absolute_difference"]
    )


def test_stable_regime():

    result = sensitivity_analysis(
        r=2.5,
        epsilon0=1e-6,
        steps=60,
    )

    assert result["first_threshold_crossing"] is None


def test_chaotic_regime():

    result = sensitivity_analysis(
        r=3.9,
        epsilon0=1e-6,
        steps=100,
    )

    assert result["first_threshold_crossing"] is not None


@pytest.mark.parametrize(
    "epsilon",
    [1e-2, 1e-3, 1e-4, -1e-4],
)
def test_quadratic_remainder(epsilon):

    r = 3.9
    x = 0.3

    exact = (
        logistic_map(x + epsilon, r)
        - logistic_map(x, r)
    )

    linear = (
        r * (1 - 2*x) * epsilon
    )

    remainder = exact - linear

    assert remainder == pytest.approx(
        -r * epsilon**2,
        abs=1e-14,
    )


def test_critical_point():

    result = sensitivity_analysis(
        r=4.0,
        x0=0.5,
        epsilon0=1e-4,
        steps=1,
    )

    epsilon = result["actual_epsilon0"]

    row = result["samples"][1]

    assert row["linear_perturbation"] == 0

    assert row["nonlinear_perturbation"] == pytest.approx(
        -4 * epsilon**2,
        abs=1e-14,
    )


def test_immediate_threshold_crossing():

    result = sensitivity_analysis(
        epsilon0=0.02,
        threshold=0.01,
        steps=10,
    )

    assert result["first_threshold_crossing"] == 0


def test_sample_count():

    result = sensitivity_analysis(steps=25)

    assert len(result["samples"]) == 26


@pytest.mark.parametrize(
    "epsilon",
    [0.0, math.inf, math.nan, 1e-30],
)
def test_invalid_perturbation(epsilon):

    with pytest.raises(ValueError):

        sensitivity_analysis(
            epsilon0=epsilon,
        )


def test_perturbed_initial_state_outside_interval():

    with pytest.raises(ValueError):

        sensitivity_analysis(
            x0=0.99,
            epsilon0=0.1,
        )


@pytest.mark.parametrize(
    "steps",
    [0, -1, 301, True],
)
def test_invalid_steps(steps):

    with pytest.raises(ValueError):

        sensitivity_analysis(steps=steps)


@pytest.mark.parametrize(
    "threshold",
    [0.0, -0.1, 1.1, math.nan],
)
def test_invalid_threshold(threshold):

    with pytest.raises(ValueError):

        sensitivity_analysis(
            threshold=threshold,
        )
