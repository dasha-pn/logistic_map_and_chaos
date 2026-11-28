import math
import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.math.experiments import validation_summary


def test_regimes_agree_with_predictions():
    report = validation_summary()
    assert report['all_regimes_match'] is True
    assert [r['observed_period'] for r in report['regimes']] == [1, 2, 4, 8, 16]
    assert all(abs(r['multiplier']) < 1 for r in report['regimes'])
    assert all(r['max_return_difference'] < 1e-8 for r in report['regimes'])


def test_thresholds_have_correct_order_and_residuals():
    report = validation_summary()
    thresholds = report['thresholds']
    assert [t['period_losing_stability'] for t in thresholds] == [1, 2, 4, 8, 16]
    assert [t['r'] for t in thresholds] == sorted(t['r'] for t in thresholds)
    assert thresholds[0]['r'] == 3
    assert thresholds[1]['r'] == pytest.approx(1 + math.sqrt(6))
    assert all(t['residual'] < 1e-8 for t in thresholds)
    assert [t['method'] for t in thresholds] == ['analytic','analytic','numerical','numerical','numerical']


@pytest.mark.parametrize('kwargs', [{'transient': 99}, {'transient': True},
                                    {'tolerance': 0}, {'tolerance': float('nan')}])
def test_invalid_parameters(kwargs):
    with pytest.raises(ValueError):
        validation_summary(**kwargs)


def test_api_contract_and_validation():
    client = TestClient(app)
    response = client.get('/api/v1/research/validation')
    assert response.status_code == 200
    data = response.json()
    assert data['all_regimes_match']
    assert len(data['thresholds']) == 5
    assert len(data['regimes']) == 5
    assert client.get('/api/v1/research/validation?transient=20').status_code == 422
    assert client.get('/api/v1/research/validation?tolerance=2').status_code == 422
