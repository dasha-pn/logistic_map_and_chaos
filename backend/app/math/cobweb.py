"""Geometric cobweb construction for the logistic map. No plotting dependencies."""
from .validation import validate_r, validate_x
from .logistic import trajectory


def cobweb_segments(r: float, x0: float, steps: int) -> list[dict]:
    """Each iterate yields a vertical then horizontal directed segment.

    The starting point is (x_n, x_n) on the diagonal, the vertical
    endpoint is (x_n, f_r(x_n)), and the horizontal endpoint is
    (f_r(x_n), f_r(x_n)) on the diagonal.
    """
    orbit = trajectory(r, x0, steps)
    segments: list[dict] = []
    for n, (x, y) in enumerate(zip(orbit, orbit[1:])):
        segments.extend([
            {'iteration': n, 'kind': 'vertical', 'x1': x, 'y1': x, 'x2': x, 'y2': y},
            {'iteration': n, 'kind': 'horizontal', 'x1': x, 'y1': y, 'x2': y, 'y2': y},
        ])
    return segments


def cobweb_explorer(r: float, x0: float, steps: int = 30,
                    curve_points: int = 401) -> dict:
    """Framework-independent JSON-ready data for an interactive React chart."""
    validate_r(r)
    validate_x(x0)
    if not isinstance(steps, int) or isinstance(steps, bool) or not 0 <= steps <= 2000:
        raise ValueError('steps must be an integer between 0 and 2000')
    if (not isinstance(curve_points, int) or isinstance(curve_points, bool)
            or not 2 <= curve_points <= 2001):
        raise ValueError('curve_points must be an integer between 2 and 2001')
    orbit = trajectory(r, x0, steps)
    xs = [i / (curve_points - 1) for i in range(curve_points)]
    return {
        'r': r,
        'x0': x0,
        'steps': steps,
        'curve': [{'x': x, 'y': r * x * (1 - x)} for x in xs],
        'diagonal': [{'x': 0.0, 'y': 0.0}, {'x': 1.0, 'y': 1.0}],
        'trajectory': orbit,
        'segments': cobweb_segments(r, x0, steps),
        'coordinates': {'x_min': 0.0, 'x_max': 1.0, 'y_min': 0.0, 'y_max': 1.0},
    }
