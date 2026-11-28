import math
import pytest
from fastapi.testclient import TestClient
from app.core import logistic_map, derivative, fixed_points, trajectory, cobweb, period_two_cycle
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

def test_fixed_point_stability():
    p = fixed_points(2.5)
    assert len(p) == 2
    assert p[1]['x'] == pytest.approx(0.6)
    assert p[1]['multiplier'] == pytest.approx(-0.5)
    assert p[1]['classification'] == 'attracting'
    assert fixed_points(3.0)[1]['classification'] == 'nonhyperbolic_attracting'

def test_orbit_and_cobweb():
    assert trajectory(4, 0.25, 2) == pytest.approx([0.25, 0.75, 0.75])
    assert len(cobweb(4, 0.25, 2)) == 4

def test_invalid_parameter():
    with pytest.raises(ValueError):
        trajectory(4.1, .2, 10)

def test_api():
    response = client.post('/api/v1/trajectory', json={'r': 4, 'x0': .25, 'steps': 2})
    assert response.status_code == 200
    assert response.json()['trajectory'] == pytest.approx([.25,.75,.75])
    assert client.get('/api/v1/fixed-points?r=5').status_code == 422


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

def test_nonhyperbolic_api():
    response = client.get('/api/v1/fixed-points?r=3')
    assert response.status_code == 200
    assert response.json()['fixed_points'][1]['classification'] == 'nonhyperbolic_attracting'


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


def test_period_two_api():
    response = client.get('/api/v1/period-2', params={'r': 3.2})
    assert response.status_code == 200
    data = response.json()
    assert data['exists'] is True
    assert data['classification'] == 'attracting'
    assert len(data['points']) == 2
    assert client.get('/api/v1/period-2?r=4.5').status_code == 422

# Step 4: numerical period-doubling cascade
from app.core import (iterate_with_multiplier, period_multiplier,
                      detect_attracting_period, period_doubling_threshold)

def test_chain_rule_multiplier():
    x, r = .24, 3.5
    y, multiplier = iterate_with_multiplier(x, r, 4)
    h = 1e-7
    finite_difference = (iterate_with_multiplier(x+h, r, 4)[0] -
                         iterate_with_multiplier(x-h, r, 4)[0])/(2*h)
    assert multiplier == pytest.approx(finite_difference, abs=2e-7)
    assert y == pytest.approx(trajectory(r, x, 4)[-1])

@pytest.mark.parametrize('r, expected', [(2.5, 1), (3.2, 2), (3.5, 4),
                                         (3.55, 8), (3.566, 16)])
def test_detect_stable_periods(r, expected):
    result = detect_attracting_period(r)
    assert result['status'] == 'detected'
    assert result['period'] == expected
    assert abs(result['multiplier']) < 1


def test_period_detector_does_not_claim_chaos():
    result = detect_attracting_period(3.9)
    assert result['status'] == 'undetermined'
    assert result['period'] is None


@pytest.mark.parametrize('p, expected', [(4, 3.54409035955), (8, 3.5644072661),
                                         (16, 3.5687594195)])
def test_numerical_bifurcations(p, expected):
    result = period_doubling_threshold(p)
    assert result['r'] == pytest.approx(expected, abs=2e-8)
    assert result['residual'] < 1e-8
    assert result['multiplier'] == pytest.approx(-1, abs=1e-8)
    points = result['points']
    assert len(points) == p
    assert len(set(round(v, 7) for v in points)) == p
    assert period_multiplier(points, result['r']) == pytest.approx(-1, abs=1e-8)


def test_period_api():
    response = client.get('/api/v1/period-doubling?period=8')
    assert response.status_code == 200
    assert response.json()['period'] == 8
    assert client.get('/api/v1/period-doubling?period=6').status_code == 422
    response = client.get('/api/v1/period-detection?r=3.5')
    assert response.status_code == 200
    assert response.json()['period'] == 4
    assert client.get('/api/v1/period-detection?r=3.5&max_period=7').status_code == 422
