
import math

import pytest

from app.math.predictability import (
    theoretical_horizon,
    predictability_analysis,
)


# ===== Analytical validation =====


def test_theoretical_horizon():
    expected = math.log(0.01 / 1e-6) / math.log(2)

    actual = theoretical_horizon(
        exponent=math.log(2),
        epsilon0=1e-6,
        threshold=0.01,
    )

    assert actual == pytest.approx(expected)


def test_additional_decimal_digit():
    """One additional decimal digit adds log(10)/lambda steps."""

    exponent = math.log(2)

    t1 = theoretical_horizon(
        exponent=exponent,
        epsilon0=1e-6,
    )

    t2 = theoretical_horizon(
        exponent=exponent,
        epsilon0=1e-7,
    )

    expected = math.log(10) / exponent

    assert t2 - t1 == pytest.approx(expected)


def test_negative_initial_perturbation():
    positive = theoretical_horizon(
        exponent=0.5,
        epsilon0=1e-6,
    )

    negative = theoretical_horizon(
        exponent=0.5,
        epsilon0=-1e-6,
    )

    assert positive == pytest.approx(negative)


@pytest.mark.parametrize(
    "exponent",
    [-1.0, -0.5, 0.0, -math.inf],
)
def test_nonpositive_exponent(exponent):

    assert theoretical_horizon(
        exponent=exponent,
        epsilon0=1e-6,
    ) is None


def test_immediate_threshold_crossing():

    assert theoretical_horizon(
        exponent=0.5,
        epsilon0=0.02,
        threshold=0.01,
    ) == 0.0


# ===== Dynamical regimes =====


@pytest.mark.parametrize("r", [2.5, 3.2])
def test_stable_regime(r):

    result = predictability_analysis(r=r)

    assert result["theoretical_horizon"] is None
    assert result["observed_horizon"] is None
    assert result["linear_horizon"] is None


def test_periodic_window_transient():

    result = predictability_analysis(
        r=3.83,
        x0=0.3,
        epsilon0=1e-6,
    )

    assert result["lyapunov_exponent"] < 0

    assert result["theoretical_horizon"] is None

    assert result["observed_horizon"] is not None


@pytest.mark.parametrize("r", [3.9, 4.0])
def test_chaotic_regime(r):

    result = predictability_analysis(r=r)

    assert result["lyapunov_exponent"] > 0

    assert result["theoretical_horizon"] is not None

    assert result["linear_horizon"] is not None

    assert result["observed_horizon"] is not None


@pytest.mark.parametrize(
    "r",
    [2.5, 3.2, 3.83, 3.9, 4.0],
)
def test_rigorous_lower_bound(r):

    result = predictability_analysis(r=r)

    observed = result["observed_horizon"]
    lower = result["rigorous_lower_bound"]

    if observed is not None and lower is not None:

        assert observed >= lower - 1e-10


def test_prediction_error():

    result = predictability_analysis(r=3.9)

    expected = abs(
        result["theoretical_horizon"]
        - result["observed_horizon"]
    )

    assert result[
        "absolute_prediction_error"
    ] == pytest.approx(expected)


# ===== Finite-time exponent =====


def test_finite_time_sample_count():

    result = predictability_analysis(
        r=3.9,
        steps=40,
    )

    assert len(
        result["finite_time_exponents"]
    ) == 41


def test_initial_finite_time_exponent():

    result = predictability_analysis(r=3.9)

    first = result["finite_time_exponents"][0]

    assert first["step"] == 0
    assert first["finite_time_exponent"] is None


def test_critical_derivative():

    result = predictability_analysis(
        r=4.0,
        x0=0.5,
        epsilon0=1e-6,
        steps=20,
        transient=0,
    )

    sample = result["finite_time_exponents"][1]

    assert sample["critical_derivative_encountered"]

    assert sample["finite_time_exponent"] is None


# ===== Input validation =====


@pytest.mark.parametrize(
    "epsilon",
    [0, math.inf, math.nan],
)
def test_invalid_initial_error(epsilon):

    with pytest.raises(ValueError):

        theoretical_horizon(
            exponent=0.5,
            epsilon0=epsilon,
        )


@pytest.mark.parametrize(
    "threshold",
    [0, -0.1, 1.1, math.nan],
)
def test_invalid_threshold(threshold):

    with pytest.raises(ValueError):

        theoretical_horizon(
            exponent=0.5,
            epsilon0=1e-6,
            threshold=threshold,
        )
