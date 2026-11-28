import math
import pytest
from fastapi.testclient import TestClient
from app.core import (logistic_map, derivative, fixed_points, trajectory, cobweb,
                      period_two_cycle, iterate_with_multiplier, period_multiplier,
                      detect_attracting_period, period_doubling_threshold)
from app.main import app
client = TestClient(app)

def test_fixed_point_stability():
    p = fixed_points(2.5)
    assert len(p) == 2
    assert p[1]['x'] == pytest.approx(0.6)
    assert p[1]['multiplier'] == pytest.approx(-0.5)
    assert p[1]['classification'] == 'attracting'
    assert fixed_points(3.0)[1]['classification'] == 'nonhyperbolic_attracting'

def test_nonhyperbolic_attracting_r1():
    fp = fixed_points(1.0)[0]
    assert fp['classification'] == 'nonhyperbolic_attracting'
    values = trajectory(1.0, 0.3, 1000)
    assert all(values[i+1] < values[i] for i in range(len(values)-1))
    for n, value in enumerate(values):
        assert value <= 1 / (n + 1 / 0.3) + 1e-14

def test_r3_second_iterate_exact_identity():
    for y in (-0.14, -0.05, 0.03, 0.13):
        x = 2 / 3 + y
        second = logistic_map(logistic_map(x, 3.0), 3.0) - 2 / 3
        predicted = y - 18*y**3 - 27*y**4
        assert second == pytest.approx(predicted, abs=1e-14)
        assert abs(second) < abs(y)
