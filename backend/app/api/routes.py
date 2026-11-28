from fastapi import APIRouter, HTTPException, Query
from .schemas import Parameters, BifurcationParameters, CobwebExplorerParameters, TransientAccuracyParameters, PrecisionAccuracyParameters
from ..math.logistic import trajectory, cobweb
from ..math.stability import fixed_points
from ..math.cycles import period_two_cycle, period_doubling_threshold, detect_attracting_period
from ..math.bifurcation import bifurcation_data
from ..math.cobweb import cobweb_explorer
from ..math.accuracy import transient_convergence, precision_divergence
from ..math.experiments import validation_summary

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
