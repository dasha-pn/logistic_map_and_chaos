from typing import Literal
from pydantic import BaseModel, Field

class Parameters(BaseModel):
    r: float = Field(ge=0, le=4, allow_inf_nan=False)
    x0: float = Field(ge=0, le=1, allow_inf_nan=False)
    steps: int = Field(ge=0, le=10000)

class BifurcationParameters(BaseModel):
    r_min: float = Field(default=2.5, ge=0, le=4, allow_inf_nan=False)
    r_max: float = Field(default=4.0, ge=0, le=4, allow_inf_nan=False)
    r_count: int = Field(default=600, ge=2, le=5000)
    x0: float = Field(default=0.271828, ge=0, le=1, allow_inf_nan=False)
    transient: int = Field(default=1000, ge=0, le=100_000)
    samples_per_r: int = Field(default=100, ge=1, le=1000)

class CobwebExplorerParameters(BaseModel):
    r: float = Field(default=3.2, ge=0, le=4, allow_inf_nan=False)
    x0: float = Field(default=0.2, ge=0, le=1, allow_inf_nan=False)
    steps: int = Field(default=30, ge=0, le=2000)
    curve_points: int = Field(default=401, ge=2, le=2001)

class TransientAccuracyParameters(BaseModel):
    r: float = Field(default=3.2, ge=0, le=4, allow_inf_nan=False)
    x0: float = Field(default=0.2, ge=0, le=1, allow_inf_nan=False)
    period: int = Field(default=2)
    transients: list[int] = Field(default_factory=lambda: [10, 30, 100, 300, 1000, 3000], min_length=1, max_length=30)

class PrecisionAccuracyParameters(BaseModel):
    r: float = Field(default=4.0, ge=0, le=4, allow_inf_nan=False)
    x0: float = Field(default=0.2, ge=0, le=1, allow_inf_nan=False)
    steps: int = Field(default=70, ge=1, le=300)
    threshold: float = Field(default=0.01, gt=0, le=1, allow_inf_nan=False)

class ContinuousDiscreteParameters(BaseModel):
    x0: float = Field(default=0.2, ge=0, le=1, allow_inf_nan=False)
    a: float = Field(default=1.0, gt=0, le=100, allow_inf_nan=False)
    h: float = Field(default=0.5, gt=0, le=10, allow_inf_nan=False)
    steps: int = Field(default=40, ge=1, le=5000)

class PopulationScenarioParameters(BaseModel):
    scenario: Literal[
        'extinction',
        'carrying_capacity',
        'damped_overshoot',
        'two_year_cycle',
        'chaotic_outbreaks',
    ] = Field(default='chaotic_outbreaks')
    r: float | None = Field(default=None, ge=0, le=4, allow_inf_nan=False)
    x0: float | None = Field(default=None, ge=0, le=1, allow_inf_nan=False)
    steps: int | None = Field(default=None, ge=1, le=5000)

class ChaosControlParameters(BaseModel):
    r: float = Field(default=3.9, ge=0, le=4, allow_inf_nan=False)
    x0: float = Field(default=0.3, ge=0, le=1, allow_inf_nan=False)
    k: float = Field(default=1.9, ge=-20, le=20, allow_inf_nan=False)
    steps: int = Field(default=80, ge=1, le=5000)
    control_start: int = Field(default=20, ge=0, le=5000)
    mode: Literal['global', 'local'] = Field(default='local')
    activation_radius: float = Field(default=0.15, gt=0, le=1, allow_inf_nan=False)
    target: Literal['nonzero', 'zero'] = Field(default='nonzero')
    settling_tolerance: float = Field(default=1e-4, gt=0, le=0.1, allow_inf_nan=False)

class ControlGainSweepParameters(BaseModel):
    r: float = Field(default=3.9, ge=0, le=4, allow_inf_nan=False)
    x0: float = Field(default=0.3, ge=0, le=1, allow_inf_nan=False)
    k_min: float = Field(default=0.5, ge=-20, le=20, allow_inf_nan=False)
    k_max: float = Field(default=3.2, ge=-20, le=20, allow_inf_nan=False)
    k_count: int = Field(default=55, ge=2, le=500)
    steps: int = Field(default=120, ge=1, le=2000)
    control_start: int = Field(default=20, ge=0, le=2000)
    mode: Literal['global', 'local'] = Field(default='local')
    activation_radius: float = Field(default=0.15, gt=0, le=1, allow_inf_nan=False)
