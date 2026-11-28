import math
import pytest
from fastapi.testclient import TestClient
from app.core import (logistic_map, derivative, fixed_points, trajectory, cobweb,
                      period_two_cycle, iterate_with_multiplier, period_multiplier,
                      detect_attracting_period, period_doubling_threshold)
from app.main import app
client = TestClient(app)

def test_period_two_nonexistence_and_merging():
    for r in (0, 1, 2.9, 3):
        result = period_two_cycle(r)
        assert result['exists'] is False
        assert result['points'] == []
        assert result['multiplier'] is None

def test_period_two_orbit_and_multiplier():
    for r in (3.001, 3.2, 1 + 6 ** 0.5, 3.6, 4.0):
        result = period_two_cycle(r)
        x_minus, x_plus = result['points']
        assert 0 < x_minus < x_plus < 1
        assert logistic_map(x_minus, r) == pytest.approx(x_plus, abs=1e-12)
        assert logistic_map(x_plus, r) == pytest.approx(x_minus, abs=1e-12)
        assert derivative(x_minus, r) * derivative(x_plus, r) == pytest.approx(result['multiplier'], abs=1e-12)

def test_period_two_stability_intervals():
    assert period_two_cycle(3.2)['classification'] == 'attracting'
    assert period_two_cycle(3.6)['classification'] == 'repelling'
    threshold = 1 + 6 ** 0.5
    value = period_two_cycle(threshold)
    assert value['classification'] == 'nonhyperbolic'
    assert value['multiplier'] == pytest.approx(-1)
    assert period_two_cycle(3.0)['classification'] == 'does_not_exist'

def test_chain_rule_multiplier():
    x, r = .24, 3.5
    y, multiplier = iterate_with_multiplier(x, r, 4)
    h = 1e-7
    finite_difference = (iterate_with_multiplier(x+h, r, 4)[0] -
                         iterate_with_multiplier(x-h, r, 4)[0])/(2*h)
    assert multiplier == pytest.approx(finite_difference, abs=2e-7)
    assert y == pytest.approx(trajectory(r, x, 4)[-1])

@pytest.mark.parametrize('r, expected', [(2.5, 1), (3.2, 2), (3.5, 4), (3.55, 8), (3.566, 16)])
def test_detect_stable_periods(r, expected):
    result = detect_attracting_period(r)
    assert result['status'] == 'detected'
    assert result['period'] == expected
    assert abs(result['multiplier']) < 1

def test_period_detector_does_not_claim_chaos():
    result = detect_attracting_period(3.9)
    assert result['status'] == 'undetermined'
    assert result['period'] is None

@pytest.mark.parametrize('p, expected', [(4, 3.54409035955), (8, 3.5644072661), (16, 3.5687594195)])
def test_numerical_bifurcations(p, expected):
    result = period_doubling_threshold(p)
    assert result['r'] == pytest.approx(expected, abs=2e-8)
    assert result['residual'] < 1e-8
    assert result['multiplier'] == pytest.approx(-1, abs=1e-8)
    points = result['points']
    assert len(points) == p
    assert len(set(round(v, 7) for v in points)) == p
    assert period_multiplier(points, result['r']) == pytest.approx(-1, abs=1e-8)
