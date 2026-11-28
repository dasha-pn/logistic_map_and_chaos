from math import isfinite

def validate_r(r: float) -> None:
    if not isfinite(r) or not 0 <= r <= 4:
        raise ValueError('r must be finite and in [0,4]')

def validate_x(x: float) -> None:
    if not isfinite(x) or not 0 <= x <= 1:
        raise ValueError('x must be finite and in [0,1]')
