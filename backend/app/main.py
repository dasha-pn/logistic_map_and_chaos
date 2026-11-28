"""HTTP API for the Part I logistic-map research module."""
from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from .core import fixed_points, trajectory, cobweb, period_two_cycle

app = FastAPI(title='Logistic Map — Stability & Bifurcations API', version='0.1.0')

# Local development only. For deployment, set your real frontend domain.
app.add_middleware(
    CORSMiddleware,
    allow_origins=['http://localhost:5173', 'http://127.0.0.1:5173',
                   'http://localhost:3000', 'http://127.0.0.1:3000'],
    allow_credentials=False,
    allow_methods=['GET', 'POST'],
    allow_headers=['Content-Type'],
)

class Parameters(BaseModel):
    r: float = Field(ge=0, le=4, allow_inf_nan=False)
    x0: float = Field(ge=0, le=1, allow_inf_nan=False)
    steps: int = Field(ge=0, le=10000)

@app.get('/api/v1/health')
def health():
    return {'status': 'ok', 'module': 'stability-and-bifurcations'}

@app.get('/api/v1/fixed-points')
def get_fixed_points(r: float = Query(ge=0, le=4, allow_inf_nan=False)):
    return {'r': r, 'fixed_points': fixed_points(r)}

@app.post('/api/v1/trajectory')
def get_trajectory(params: Parameters):
    return {'r': params.r, 'x0': params.x0, 'steps': params.steps,
            'trajectory': trajectory(params.r, params.x0, params.steps)}

@app.post('/api/v1/cobweb')
def get_cobweb(params: Parameters):
    return {'r': params.r, 'x0': params.x0, 'steps': params.steps,
            'segments': cobweb(params.r, params.x0, params.steps)}


@app.get('/api/v1/period-2')
def get_period_two(r: float = Query(ge=0, le=4, allow_inf_nan=False)):
    """Return the analytically derived period-2 orbit and its multiplier."""
    return period_two_cycle(r)
