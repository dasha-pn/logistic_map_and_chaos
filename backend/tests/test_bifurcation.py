import math
import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.math.bifurcation import bifurcation_data
from app.math.logistic import trajectory

client = TestClient(app)

def test_shape_and_alignment():
    result = bifurcation_data(2.5, 3.5, r_count=3, x0=0.2, transient=20, samples_per_r=4)
    assert result['total_points'] == 12
    assert result['r_values'] == pytest.approx([2.5, 3.0, 3.5]*4)
    assert len(result['x_values']) == 12
    assert all(0 <= x <= 1 for x in result['x_values'])
    assert all(math.isfinite(x) for x in result['x_values'])

def test_fixed_point_convergence():
    result = bifurcation_data(2.45, 2.55, r_count=3, transient=200, samples_per_r=8)
    middle = result['x_values'][1::3]
    assert middle == pytest.approx([0.6]*8, abs=1e-12)

def test_matches_scalar_iteration():
    result = bifurcation_data(3.2, 3.3, r_count=2, x0=0.2, transient=20, samples_per_r=4)
    expected = trajectory(3.2, 0.2, 24)[21:25]
    assert result['x_values'][::2] == pytest.approx(expected)

def test_reject_invalid_ranges_and_limits():
    with pytest.raises(ValueError, match='r_min'):
        bifurcation_data(3.5, 3.1)
    with pytest.raises(ValueError, match='total output'):
        bifurcation_data(r_count=5000, samples_per_r=101)
    with pytest.raises(ValueError, match='r_count'):
        bifurcation_data(r_count=True)

def test_api_bifurcation_and_validation():
    payload = {'r_min':3.1,'r_max':3.3,'r_count':4,
               'x0':0.2,'transient':100,'samples_per_r':5}
    response = client.post('/api/v1/bifurcation', json=payload)
    assert response.status_code == 200
    assert response.json()['total_points'] == 20
    assert len(response.json()['x_values']) == 20
    assert client.post('/api/v1/bifurcation', json={**payload, 'r_max':3}).status_code == 422
    assert client.post('/api/v1/bifurcation', json={**payload, 'r_count':5000,'samples_per_r':101}).status_code == 422
