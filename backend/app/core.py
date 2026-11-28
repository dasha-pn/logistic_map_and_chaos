"""Backward-compatible imports. New code should use app.math modules.

Maintaining these exports keeps existing notebooks and external integration
working while we split the mathematical library by topic.
"""
from .math.validation import validate_r, validate_x
from .math.logistic import logistic_map, derivative, trajectory, cobweb
from .math.stability import fixed_points
from .math.cycles import (period_two_cycle, iterate_with_multiplier,
                          period_multiplier, detect_attracting_period,
                          period_doubling_threshold)
from .math.bifurcation import bifurcation_data

from .math.cobweb import cobweb_explorer, cobweb_segments

from .math.accuracy import transient_convergence, precision_divergence
