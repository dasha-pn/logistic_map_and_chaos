from typing import Literal
from fastapi import APIRouter, HTTPException, Query
from .schemas import (
    Parameters,
    BifurcationParameters,
    CobwebExplorerParameters,
    TransientAccuracyParameters,
    PrecisionAccuracyParameters,
    ContinuousDiscreteParameters,
    PopulationScenarioParameters,
    ChaosControlParameters,
    ControlGainSweepParameters,
)
from ..math.logistic import trajectory, cobweb
from ..math.stability import fixed_points
from ..math.cycles import period_two_cycle, period_doubling_threshold, detect_attracting_period
from ..math.bifurcation import bifurcation_data
from ..math.cobweb import cobweb_explorer
from ..math.accuracy import transient_convergence, precision_divergence
from ..math.experiments import validation_summary
from ..math.continuous import POPULATION_SCENARIOS, compare_continuous_discrete, euler_to_logistic_params, population_scenario
from ..math.feigenbaum import feigenbaum_bifurcation_cascade, feigenbaum_superstable_cascade
from ..math.control import control_gain_sweep, control_stability_range, simulate_chaos_control

router = APIRouter(prefix='/api/v1', tags=['Logistic Map - Part I'])

@router.get('/health')
def health():
    return {'status': 'ok', 'module': 'stability-and-bifurcations'}

@router.get('/fixed-points')
def get_fixed_points(r: float = Query(ge=0, le=4, allow_inf_nan=False)):
    return {'r': r, 'fixed_points': fixed_points(r)}

@router.post('/trajectory')
def get_trajectory(params: Parameters):
    return {'r': params.r, 'x0': params.x0, 'steps': params.steps,
            'trajectory': trajectory(params.r, params.x0, params.steps)}

@router.post('/cobweb')
def get_cobweb(params: Parameters):
    return {'r': params.r, 'x0': params.x0, 'steps': params.steps,
            'segments': cobweb(params.r, params.x0, params.steps)}

@router.get('/period-2')
def get_period_two(r: float = Query(ge=0, le=4, allow_inf_nan=False)):
    return period_two_cycle(r)

@router.get('/period-doubling')
def get_period_doubling(period: int = Query(ge=4, le=16)):
    if period not in (4, 8, 16):
        raise HTTPException(status_code=422, detail='period must be 4, 8 or 16')
    return period_doubling_threshold(period)

@router.get('/period-detection')
def get_period_detection(
    r: float = Query(ge=0, le=4, allow_inf_nan=False),
    x0: float = Query(default=0.271828, ge=0, le=1, allow_inf_nan=False),
    transient: int = Query(default=3000, ge=0, le=100_000),
    max_period: int = Query(default=32, ge=1, le=256),
    tolerance: float = Query(default=1e-8, gt=0, le=1e-3, allow_inf_nan=False),
):
    if max_period & (max_period - 1):
        raise HTTPException(status_code=422, detail='max_period must be a power of two')
    return detect_attracting_period(r, x0, transient, max_period, tolerance)

@router.post('/bifurcation')
def get_bifurcation(params: BifurcationParameters):
    try:
        return bifurcation_data(**params.model_dump())
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

@router.post('/cobweb-explorer')
def get_cobweb_explorer(params: CobwebExplorerParameters):
    """Return chart-ready curve, diagonal, indexed iterate segments and orbit."""
    return cobweb_explorer(**params.model_dump())

@router.post('/accuracy/transients')
def get_transient_accuracy(params: TransientAccuracyParameters):
    try:
        return transient_convergence(**params.model_dump())
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

@router.post('/accuracy/precision')
def get_precision_accuracy(params: PrecisionAccuracyParameters):
    try:
        return precision_divergence(**params.model_dump())
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

@router.get('/research/validation')
def get_validation_summary(
    transient: int = Query(default=10000, ge=100, le=100000),
    tolerance: float = Query(default=1e-8, gt=0, le=1e-3, allow_inf_nan=False),
):
    """A reproducible theory-vs-numerics report for selected period-doubling windows."""
    return validation_summary(transient=transient, tolerance=tolerance)

@router.get('/euler-mapping')
def get_euler_mapping(
    h: float = Query(default=0.5, gt=0, le=10, allow_inf_nan=False),
    a: float = Query(default=1.0, gt=0, le=100, allow_inf_nan=False),
    y0: float | None = Query(default=None, ge=0, le=1, allow_inf_nan=False),
):
    try:
        return euler_to_logistic_params(h=h, a=a, y0=y0)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@router.post('/continuous-vs-discrete')
def get_continuous_vs_discrete(params: ContinuousDiscreteParameters):
    try:
        return compare_continuous_discrete(**params.model_dump())
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@router.get('/scenarios')
def get_scenarios():
    return {
        'scenarios': [
            {'id': key, **meta}
            for key, meta in POPULATION_SCENARIOS.items()
        ]
    }


@router.post('/population-scenario')
def get_population_scenario(params: PopulationScenarioParameters):
    try:
        return population_scenario(**params.model_dump())
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@router.get('/feigenbaum/bifurcation')
def get_feigenbaum_bifurcation(max_doublings: int = Query(default=6, ge=2, le=7)):
    try:
        return feigenbaum_bifurcation_cascade(max_doublings=max_doublings)
    except (ValueError, RuntimeError) as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@router.get('/feigenbaum/superstable')
def get_feigenbaum_superstable(max_k: int = Query(default=8, ge=2, le=9)):
    try:
        return feigenbaum_superstable_cascade(max_k=max_k)
    except (ValueError, RuntimeError) as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@router.get('/control/stability-range')
def get_control_stability_range(
    r: float = Query(default=3.9, ge=0, le=4, allow_inf_nan=False),
    target: Literal['nonzero', 'zero'] = Query(default='nonzero'),
):
    try:
        return control_stability_range(r=r, target=target)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@router.post('/control/simulate')
def get_chaos_control_simulation(params: ChaosControlParameters):
    try:
        return simulate_chaos_control(**params.model_dump())
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@router.post('/control/gain-sweep')
def get_chaos_control_gain_sweep(params: ControlGainSweepParameters):
    try:
        return control_gain_sweep(**params.model_dump())
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
