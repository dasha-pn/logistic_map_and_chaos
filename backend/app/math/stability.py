from .validation import validate_r
from .logistic import derivative

def fixed_points(r: float) -> list[dict]:
    validate_r(r)
    values = [0.0]
    if r > 1:
        values.append(1 - 1 / r)
    out = []
    for x in values:
        multiplier = derivative(x, r)
        magnitude = abs(multiplier)
        classification = ('nonhyperbolic_attracting'
                          if (r == 1.0 and x == 0.0) or (r == 3.0 and x > 0.0)
                          else 'nonhyperbolic' if abs(magnitude - 1) <= 1e-12
                          else 'attracting' if magnitude < 1 else 'repelling')
        out.append({'x': x, 'multiplier': multiplier, 'classification': classification,
                    'stability_domain': '[0,1]',
                    'note': ('attracting only relative to [0,1], not on R'
                             if r == 1.0 and x == 0.0 else
                             'nonhyperbolic, asymptotically stable via second iterate'
                             if r == 3.0 and x > 0.0 else None)})
    return out
