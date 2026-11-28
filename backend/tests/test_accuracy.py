"""Numerical validation of convergence diagnostics and floating precision."""
import math
import numpy as np
import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.math.accuracy import transient_convergence, precision_divergence

client = TestClient(app)


def test_fixed_point_return_defect_shrinks():
    d = transient_convergence(r=2.5, x0=0.23, period=1, transients=[0, 5, 20, 80])
    values = [row['max_return_error'] for row in d['measurements']]
    assert values[0] > values[1] > values[2]
    assert values[-1] < 1e-12


def test_period_two_return_defect_shrinks():
    d = transient_convergence(r=3.2, x0=0.2, period=2, transients=[0, 20, 200, 2000])
    values = [row['max_return_error'] for row in d['measurements']]
    assert values[0] > values[1] > values[2]
    assert values[-1] < 1e-12


def test_transients_can_be_unsorted_with_duplicate_entries():
    d = transient_convergence(r=3.2, period=2, transients=[100, 0, 100])
    assert d['measurements'][0] == d['measurements'][2]
    assert d['measurements'][1]['transient'] == 0


@pytest.mark.parametrize('kwargs', [
    {'period': 3}, {'transients': []}, {'transients': [1.5]},
    {'transients': [-1]}, {'transients': [50_001]},
    {'r': float('nan')}, {'x0': -0.1},
])
def test_transient_validation(kwargs):
    with pytest.raises(ValueError):
        transient_convergence(**({"r": 3.2} | kwargs))


def test_precision_step_zero_is_float32_quantized_initial_value():
    d = precision_divergence(r=4, x0=0.2, steps=40, threshold=0.01)
    first = d['samples'][0]
    assert first['float32'] == float(np.float32(0.2))
    assert first['float64'] == 0.2
    assert first['absolute_difference'] == pytest.approx(abs(float(np.float32(.2)) - .2))
    assert d['first_threshold_crossing'] is not None
    assert d['first_threshold_crossing'] > 0
    assert d['samples'][d['first_threshold_crossing']]['absolute_difference'] >= 0.01


def test_precision_no_forced_crossing_at_stable_fixed_point():
    d = precision_divergence(r=2, x0=0.5, steps=40, threshold=0.01)
    assert d['first_threshold_crossing'] is None
    assert all(p['absolute_difference'] == 0 for p in d['samples'])


@pytest.mark.parametrize('kwargs', [{'steps': 0},{'steps': 301}, {'steps': True},
                                    {'threshold': 0}, {'threshold': float('nan')},
                                    {'r': 5}, {'x0': -0.1}])
def test_precision_validation(kwargs):
    with pytest.raises(ValueError):
        precision_divergence(**kwargs)


def test_transient_accuracy_api():
    res=client.post('/api/v1/accuracy/transients',json={'r':3.2,'x0':.2,'period':2,'transients':[0,30,300]})
    assert res.status_code == 200
    assert len(res.json()['measurements']) == 3
    assert res.json()['measurements'][-1]['max_return_error'] < 1e-8
    assert client.post('/api/v1/accuracy/transients',json={'period':3}).status_code == 422
    assert client.post('/api/v1/accuracy/transients',json={'transients':[50001]}).status_code == 422


def test_precision_accuracy_api():
    res=client.post('/api/v1/accuracy/precision',json={'r':4,'x0':.2,'steps':50,'threshold':.01})
    assert res.status_code == 200
    assert len(res.json()['samples']) == 51
    assert res.json()['first_threshold_crossing'] is not None
    assert client.post('/api/v1/accuracy/precision',json={'steps':0}).status_code == 422
