"""API endpoints for chaos, sensitivity, and predictability."""

import math

from fastapi import APIRouter, HTTPException

from .chaos_schemas import (
    LyapunovRequest,
    LyapunovSpectrumRequest,
    SensitivityRequest,
    PredictabilityRequest,
)

from ..math.lyapunov import (
    lyapunov_exponent,
    lyapunov_spectrum,
    classify_lyapunov,
)
from ..math.sensitivity import sensitivity_analysis
from ..math.predictability import predictability_analysis


router = APIRouter(
    prefix="/api/v1/chaos",
    tags=["Chaos & Predictability"],
)


def ensure_json_safe(value):
    """Reject non-finite results that cannot be serialized."""

    if isinstance(value, float) and not math.isfinite(value):
        raise ValueError(
            "Numerical calculation produced a non-finite result."
        )

    if isinstance(value, dict):
        for item in value.values():
            ensure_json_safe(item)

    elif isinstance(value, (list, tuple)):
        for item in value:
            ensure_json_safe(item)

    return value


def calculate(function, **parameters):
    """Convert mathematical errors into HTTP validation errors."""

    try:
        result = function(**parameters)
        return ensure_json_safe(result)

    except (ValueError, OverflowError) as error:
        raise HTTPException(
            status_code=422,
            detail=str(error),
        ) from error


@router.post("/lyapunov")
def get_lyapunov(request: LyapunovRequest):

    try:
        exponent = lyapunov_exponent(
            **request.model_dump()
        )

        return {
            **request.model_dump(),
            "lyapunov_exponent": (
                exponent if math.isfinite(exponent) else None
            ),
            "classification": classify_lyapunov(exponent),
            "critical_derivative_encountered": (
                exponent == -math.inf
            ),
        }

    except (ValueError, OverflowError) as error:
        raise HTTPException(
            status_code=422,
            detail=str(error),
        ) from error


@router.post("/lyapunov-spectrum")
def get_lyapunov_spectrum(request: LyapunovSpectrumRequest):

    if request.r_min >= request.r_max:
        raise HTTPException(
            status_code=422,
            detail="r_min must be smaller than r_max.",
        )

    workload = request.r_count * (
        request.iterations + request.transient
    )

    if workload > 5_000_000:
        raise HTTPException(
            status_code=422,
            detail="Too many iterations for one spectrum request.",
        )

    return calculate(
        lyapunov_spectrum,
        **request.model_dump(),
    )


@router.post("/sensitivity")
def get_sensitivity(request: SensitivityRequest):

    return calculate(
        sensitivity_analysis,
        **request.model_dump(),
    )


@router.post("/predictability")
def get_predictability(request: PredictabilityRequest):

    return calculate(
        predictability_analysis,
        **request.model_dump(),
    )