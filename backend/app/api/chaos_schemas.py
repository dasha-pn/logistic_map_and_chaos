"""Request schemas for chaos and predictability analysis."""

from pydantic import BaseModel, Field


class OrbitParameters(BaseModel):
    r: float = Field(
        default=3.9, ge=0, le=4, allow_inf_nan=False
    )
    x0: float = Field(
        default=0.3, ge=0, le=1, allow_inf_nan=False
    )


class LyapunovRequest(OrbitParameters):
    iterations: int = Field(default=10000, ge=1, le=100000)
    transient: int = Field(default=1000, ge=0, le=20000)


class LyapunovSpectrumRequest(BaseModel):
    r_min: float = Field(
        default=2.5, ge=0, le=4, allow_inf_nan=False
    )
    r_max: float = Field(
        default=4.0, ge=0, le=4, allow_inf_nan=False
    )
    r_count: int = Field(default=500, ge=2, le=2000)

    x0: float = Field(
        default=0.3, ge=0, le=1, allow_inf_nan=False
    )

    iterations: int = Field(default=2000, ge=1, le=20000)
    transient: int = Field(default=1000, ge=0, le=10000)


class SensitivityRequest(OrbitParameters):
    epsilon0: float = Field(
        default=1e-6, ge=-1, le=1, allow_inf_nan=False
    )
    steps: int = Field(default=60, ge=1, le=100)

    threshold: float = Field(
        default=0.01, gt=0, le=1, allow_inf_nan=False
    )


class PredictabilityRequest(SensitivityRequest):
    steps: int = Field(default=100, ge=1, le=100)
    iterations: int = Field(default=20000, ge=1, le=100000)
    transient: int = Field(default=3000, ge=0, le=20000)