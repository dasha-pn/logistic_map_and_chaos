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
