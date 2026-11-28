from .validation import validate_r, validate_x

def logistic_map(x: float, r: float) -> float:
    validate_r(r)
    validate_x(x)
    return r * x * (1 - x)

def derivative(x: float, r: float) -> float:
    validate_r(r)
    validate_x(x)
    return r * (1 - 2 * x)

def trajectory(r: float, x0: float, steps: int) -> list[float]:
    validate_r(r)
    validate_x(x0)
    if not isinstance(steps, int) or isinstance(steps, bool) or not 0 <= steps <= 100_000:
        raise ValueError('steps must be an integer between 0 and 100000')
    result = [x0]
    for _ in range(steps):
        result.append(r * result[-1] * (1 - result[-1]))
    return result

def cobweb(r: float, x0: float, steps: int) -> list[dict]:
    """Legacy API: geometry only, without iteration/type metadata."""
    from .cobweb import cobweb_segments
    return [
        {key: segment[key] for key in ('x1', 'y1', 'x2', 'y2')}
        for segment in cobweb_segments(r, x0, steps)
    ]
