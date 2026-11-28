import math
import pytest
from fastapi.testclient import TestClient
from app.core import logistic_map, derivative, fixed_points, trajectory, cobweb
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
