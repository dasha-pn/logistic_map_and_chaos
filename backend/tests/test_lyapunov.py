
import math

import pytest

from app.math.lyapunov import (
    lyapunov_exponent,
    fixed_point_lyapunov,
    classify_lyapunov,
    lyapunov_spectrum,
)


# ===== Analytical validation =====


@pytest.mark.parametrize("r", [1.5, 2.5, 2.9])
def test_stable_fixed_point(r):
    """Numerical exponent agrees with the analytical formula."""

    expected = math.log(abs(2 - r))

    actual = lyapunov_exponent(
        r=r,
        x0=0.3,
        iterations=10000,
        transient=2000,
    )

    assert actual == pytest.approx(expected, abs=1e-6)


def test_zero_fixed_point():
    result = fixed_point_lyapunov(0.5, 0.0)

    assert result == pytest.approx(math.log(0.5))


def test_exact_nonzero_fixed_point():
    r = 2.5
    x_star = 1 - 1 / r

    result = fixed_point_lyapunov(r, x_star)

    assert result == pytest.approx(math.log(abs(2 - r)))


def test_superstable_fixed_point():
    assert fixed_point_lyapunov(2.0, 0.5) == -math.inf


def test_zero_derivative():
    assert lyapunov_exponent(
        r=4.0,
        x0=0.5,
        iterations=100,
        transient=0,
    ) == -math.inf


def test_period_two_analytical():
    """Compare numerical exponent with the period-2 multiplier."""

    r = 3.2

    multiplier = -r**2 + 2*r + 4
    expected = math.log(abs(multiplier)) / 2

    actual = lyapunov_exponent(r)

    assert actual == pytest.approx(expected, abs=1e-6)


# ===== Dynamical regimes =====


def test_bifurcation_boundary():
    result = lyapunov_exponent(r=3.0)

    assert abs(result) < 1e-3


def test_period_four_regime():
    assert lyapunov_exponent(r=3.5) < 0


def test_period_three_window():
    assert lyapunov_exponent(r=3.83) < 0


def test_chaotic_regime():
    assert lyapunov_exponent(r=3.9) > 0


def test_r_equals_four():
    """Numerical verification of lambda = ln(2)."""

    actual = lyapunov_exponent(
        r=4.0,
        x0=0.3,
        iterations=20000,
        transient=1000,
    )

    assert actual == pytest.approx(
        math.log(2),
        abs=1e-3,
    )


# ===== Classification =====


def test_negative_classification():
    assert classify_lyapunov(-0.5).startswith("Contracting")


def test_positive_classification():
    assert classify_lyapunov(0.5).startswith("Expanding")


def test_near_zero_classification():
    assert classify_lyapunov(0.00001).startswith("Near zero")


# ===== Spectrum =====


def test_spectrum_dimensions():
    result = lyapunov_spectrum(
        r_min=2.5,
        r_max=4.0,
        r_count=20,
        iterations=500,
        transient=500,
    )

    assert len(result["r_values"]) == 20
    assert len(result["lyapunov_values"]) == 20
    assert len(result["classifications"]) == 20

    assert result["r_values"][0] == pytest.approx(2.5)
    assert result["r_values"][-1] == pytest.approx(4.0)


def test_spectrum_handles_infinity():
    result = lyapunov_spectrum(
        r_min=2.0,
        r_max=4.0,
        r_count=2,
        x0=0.5,
        iterations=100,
        transient=0,
    )

    assert result["lyapunov_values"][0] is None


# ===== Input validation =====


@pytest.mark.parametrize("r", [-1, 4.1, math.inf, math.nan])
def test_invalid_r(r):
    with pytest.raises(ValueError):
        lyapunov_exponent(r=r)


@pytest.mark.parametrize("x0", [-0.1, 1.1, math.nan])
def test_invalid_initial_condition(x0):
    with pytest.raises(ValueError):
        lyapunov_exponent(r=3.9, x0=x0)


@pytest.mark.parametrize("iterations", [0, -10, 1.5, True])
def test_invalid_iterations(iterations):
    with pytest.raises(ValueError):
        lyapunov_exponent(
            r=3.9,
            iterations=iterations,
        )


def test_invalid_transient():
    with pytest.raises(ValueError):
        lyapunov_exponent(
            r=3.9,
            transient=-10,
        )


def test_invalid_fixed_point():
    with pytest.raises(ValueError):
        fixed_point_lyapunov(3.9, 0.3)


def test_invalid_spectrum_range():
    with pytest.raises(ValueError):
        lyapunov_spectrum(
            r_min=4.0,
            r_max=2.5,
        )
