import math
import pytest
from fastapi.testclient import TestClient
from app.core import (logistic_map, derivative, fixed_points, trajectory, cobweb,
                      period_two_cycle, iterate_with_multiplier, period_multiplier,
                      detect_attracting_period, period_doubling_threshold)
from app.main import app
client = TestClient(app)

def test_api():
    response = client.post('/api/v1/trajectory', json={'r': 4, 'x0': .25, 'steps': 2})
    assert response.status_code == 200
    assert response.json()['trajectory'] == pytest.approx([.25,.75,.75])
    assert client.get('/api/v1/fixed-points?r=5').status_code == 422

def test_nonhyperbolic_api():
    response = client.get('/api/v1/fixed-points?r=3')
    assert response.status_code == 200
    assert response.json()['fixed_points'][1]['classification'] == 'nonhyperbolic_attracting'

def test_period_two_api():
    response = client.get('/api/v1/period-2', params={'r': 3.2})
    assert response.status_code == 200
    data = response.json()
    assert data['exists'] is True
    assert data['classification'] == 'attracting'
    assert len(data['points']) == 2
    assert client.get('/api/v1/period-2?r=4.5').status_code == 422

def test_period_api():
    response = client.get('/api/v1/period-doubling?period=8')
    assert response.status_code == 200
    assert response.json()['period'] == 8
    assert client.get('/api/v1/period-doubling?period=6').status_code == 422
    response = client.get('/api/v1/period-detection?r=3.5')
    assert response.status_code == 200
    assert response.json()['period'] == 4
    assert client.get('/api/v1/period-detection?r=3.5&max_period=7').status_code == 422
