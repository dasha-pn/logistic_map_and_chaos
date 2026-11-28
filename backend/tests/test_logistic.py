import math
import pytest
from fastapi.testclient import TestClient
from app.core import (logistic_map, derivative, fixed_points, trajectory, cobweb,
                      period_two_cycle, iterate_with_multiplier, period_multiplier,
                      detect_attracting_period, period_doubling_threshold)
from app.main import app
client = TestClient(app)

def test_logistic():
    assert logistic_map(0.5, 4) == 1.0
    assert derivative(0.5, 4) == 0.0

def test_invariance_sample_grid():
    for k in range(41):
        r = k / 10
        for j in range(101):
            assert 0 <= logistic_map(j/100, r) <= 1

def test_orbit_and_cobweb():
    assert trajectory(4, 0.25, 2) == pytest.approx([0.25, 0.75, 0.75])
    assert len(cobweb(4, 0.25, 2)) == 4

def test_invalid_parameter():
    with pytest.raises(ValueError):
        trajectory(4.1, .2, 10)
