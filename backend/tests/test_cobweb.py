"""Mathematical invariants and API contract for the cobweb explorer."""
import math
import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.math.cobweb import cobweb_explorer, cobweb_segments
from app.math.logistic import cobweb


def test_cobweb_segment_geometry():
    result = cobweb_explorer(3.2, .2, steps=2, curve_points=5)
    assert result['trajectory'] == pytest.approx([.2, .512, .7995392])
    assert len(result['segments']) == 4
    a, b, c, d = result['segments']
    assert a['kind'] == 'vertical' and b['kind'] == 'horizontal'
    assert (a['x1'], a['y1']) == pytest.approx((.2, .2))
    assert (a['x2'], a['y2']) == pytest.approx((.2, .512))
    assert (b['x1'], b['y1']) == pytest.approx((.2, .512))
    assert (b['x2'], b['y2']) == pytest.approx((.512, .512))
    assert (c['x1'], c['y1']) == pytest.approx((.512, .512))
    assert d['iteration'] == 1


def test_curve_and_diagonal_endpoints():
    data = cobweb_explorer(4, .25, 0, 5)
    assert len(data['curve']) == 5
    assert data['curve'][2] == {'x': .5, 'y': 1.0}
    assert data['diagonal'] == [{'x': 0., 'y': 0.}, {'x': 1., 'y': 1.}]
    assert data['segments'] == []
    assert data['trajectory'] == [.25]


def test_stable_fixed_point_remains_on_diagonal():
    data = cobweb_explorer(2.5, .6, 4, 11)
    assert data['trajectory'] == pytest.approx([.6]*5)
    assert all(abs(s['y2']-s['y1']) < 1e-12 for s in data['segments'])


def test_cobweb_legacy_contract():
    rows = cobweb(3.2, .2, 2)
    assert len(rows) == 4
    assert set(rows[0]) == {'x1', 'y1', 'x2', 'y2'}

@pytest.mark.parametrize('params', [
    (4.1, .2, 10, 100), (2., -0.2, 10, 100),
    (2., .2, -1, 100), (2., .2, 3, 1),
    (2., .2, 2001, 100), (2., .2, 3, 2002),
    (float('nan'), .2, 3, 100),
])
def test_invalid_math_parameters(params):
    with pytest.raises(ValueError):
        cobweb_explorer(*params)


def test_api_cobweb_explorer_contract():
    client = TestClient(app)
    reply = client.post('/api/v1/cobweb-explorer', json={
        'r': 3.2, 'x0': .2, 'steps': 2, 'curve_points': 11
    })
    assert reply.status_code == 200
    body = reply.json()
    assert len(body['curve']) == 11
    assert len(body['trajectory']) == 3
    assert [p['kind'] for p in body['segments']] == [
        'vertical', 'horizontal', 'vertical', 'horizontal'
    ]
    # Existing endpoint remains backward-compatible
    legacy = client.post('/api/v1/cobweb', json={'r':3.2,'x0':.2,'steps':2})
    assert legacy.status_code == 200
    assert len(legacy.json()['segments']) == 4


def test_api_invalid_payload():
    client = TestClient(app)
    assert client.post('/api/v1/cobweb-explorer', json={
        'r': 2, 'x0': .2, 'steps': 2, 'curve_points': 1
    }).status_code == 422
