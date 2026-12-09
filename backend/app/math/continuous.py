"""Continuous vs. discrete logistic models and Euler discretization analysis.

Part III (Block A): Population Modeling, Universality & Chaos Control.
Framework-independent mathematical computations; no FastAPI or plotting imports.
"""
from __future__ import annotations

from math import exp, isfinite, sqrt
from .validation import validate_x
from .logistic import trajectory


def _validate_positive(value: float, name: str) -> None:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not isfinite(value) or value <= 0:
        raise ValueError(f"{name} must be finite and strictly positive")


def _validate_nonnegative(value: float, name: str) -> None:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not isfinite(value) or value < 0:
        raise ValueError(f"{name} must be finite and non-negative")


def continuous_logistic_exact(t: float, x0: float, a: float) -> float:
    """Analytical solution of dx/dt = a * x * (1 - x), x(0) = x0.

    Uses the overflow-safe form x(t) = 1 / (1 + ((1 - x0) / x0) * exp(-a * t))
    for x0 in (0, 1) and t >= 0.
    """
    _validate_nonnegative(t, "t")
    validate_x(x0)
    _validate_positive(a, "a")

    if x0 == 0.0:
        return 0.0
    if x0 == 1.0:
        return 1.0

    odds = (1.0 - x0) / x0
    return 1.0 / (1.0 + odds * exp(-a * t))


def euler_to_logistic_params(h: float, a: float, y0: float | None = None) -> dict:
    """Map explicit Euler scheme y_{n+1} = y_n + h*a*y_n*(1 - y_n)
    to canonical logistic map x_{n+1} = r_eff * x_n * (1 - x_n).

    Transformation:
        r_eff = 1 + h * a
        x_n   = (h * a / (1 + h * a)) * y_n = ((r_eff - 1) / r_eff) * y_n
    """
    _validate_positive(h, "h")
    _validate_positive(a, "a")

    ha = h * a
    r_eff = 1.0 + ha
    scale_y_to_x = ha / r_eff

    x0_eff = None
    if y0 is not None:
        validate_x(y0)
        x0_eff = scale_y_to_x * y0

    if ha < 1.0:
        regime = "monotone_convergence"
    elif ha == 1.0:
        regime = "superstable_fixed_point"
    elif ha < 2.0:
        regime = "damped_oscillations"
    elif ha == 2.0:
        regime = "first_period_doubling_threshold"
    elif ha < sqrt(6.0):
        regime = "period_2_cycle"
    elif ha < 2.569945672:
        regime = "higher_period_doubling_cascade"
    elif ha <= 3.0:
        regime = "chaotic_or_periodic_window_in_invariant_domain"
    else:
        regime = "domain_escape_blowup"

    return {
        "h": float(h),
        "a": float(a),
        "ha": ha,
        "r_eff": r_eff,
        "scale_y_to_x": scale_y_to_x,
        "scale_x_to_y": r_eff / ha,
        "x0_eff": x0_eff,
        "canonical_domain_invariant": r_eff <= 4.0,
        "y_upper_bound": r_eff / ha if r_eff <= 4.0 else None,
        "regime": regime,
    }


def euler_logistic_trajectory(
    y0: float,
    a: float,
    h: float,
    steps: int,
) -> dict:
    """Iterate explicit Euler discretization y_{n+1} = y_n + h*a*y_n*(1 - y_n)."""
    validate_x(y0)
    _validate_positive(a, "a")
    _validate_positive(h, "h")
    if isinstance(steps, bool) or not isinstance(steps, int) or not 1 <= steps <= 50_000:
        raise ValueError("steps must be an integer in [1, 50000]")

    states: list[float | None] = [float(y0)]
    times = [0.0]
    escaped_step = None
    overshoot_capacity = False

    y = float(y0)
    for n in range(1, steps + 1):
        y = y + h * a * y * (1.0 - y)
        if not isfinite(y) or y < 0.0:
            if escaped_step is None:
                escaped_step = n
            states.append(y if isfinite(y) else None)
            times.append(n * h)
            break
        if y > 1.0:
            overshoot_capacity = True
        states.append(y)
        times.append(n * h)

    return {
        "y0": float(y0),
        "a": float(a),
        "h": float(h),
        "steps_requested": steps,
        "steps_computed": len(states) - 1,
        "times": times,
        "states": states,
        "escaped": escaped_step is not None,
        "escaped_step": escaped_step,
        "overshoot_carrying_capacity": overshoot_capacity,
    }


def compare_continuous_discrete(
    x0: float = 0.2,
    a: float = 1.0,
    h: float = 0.5,
    steps: int = 40,
) -> dict:
    """Compare analytical ODE solution x(t_n) against explicit Euler y_n."""
    euler = euler_logistic_trajectory(y0=x0, a=a, h=h, steps=steps)
    mapping = euler_to_logistic_params(h=h, a=a, y0=x0)

    exact_states = [
        continuous_logistic_exact(t=t, x0=x0, a=a)
        for t in euler["times"]
    ]

    errors = [
        abs(y_n - x_exact) if y_n is not None and isfinite(y_n) else None
        for y_n, x_exact in zip(euler["states"], exact_states)
    ]
    finite_errors = [e for e in errors if e is not None]

    # Verify exact algebraic conjugation when r_eff <= 4.
    conjugation_max_discrepancy = None
    if mapping["canonical_domain_invariant"] and not euler["escaped"]:
        canonical_orbit = trajectory(
            r=mapping["r_eff"],
            x0=mapping["x0_eff"],
            steps=euler["steps_computed"],
        )
        reconstructed_y = [mapping["scale_x_to_y"] * x_k for x_k in canonical_orbit]
        conjugation_max_discrepancy = max(
            abs(y_e - y_c) for y_e, y_c in zip(euler["states"], reconstructed_y)
        )

    samples = [
        {
            "step": n,
            "t": t,
            "exact_ode": x_ex,
            "euler": y_n if y_n is not None and isfinite(y_n) else None,
            "absolute_error": err,
        }
        for n, (t, x_ex, y_n, err) in enumerate(
            zip(euler["times"], exact_states, euler["states"], errors)
        )
    ]

    return {
        "x0": float(x0),
        "a": float(a),
        "h": float(h),
        "steps": steps,
        "r_eff": mapping["r_eff"],
        "regime": mapping["regime"],
        "escaped": euler["escaped"],
        "escaped_step": euler["escaped_step"],
        "overshoot_carrying_capacity": euler["overshoot_carrying_capacity"],
        "max_discretization_error": max(finite_errors) if finite_errors else None,
        "final_discretization_error": finite_errors[-1] if finite_errors else None,
        "conjugation_max_discrepancy": conjugation_max_discrepancy,
        "samples": samples,
        "interpretation": (
            "The scalar autonomous ODE dx/dt = a*x*(1-x) has monotone solutions "
            "and no nontrivial periodic orbits; oscillations and chaos in the "
            "discrete model arise from finite step size h (r_eff = 1 + h*a)."
        ),
    }


POPULATION_SCENARIOS: dict[str, dict] = {
    "extinction": {
        "name": "Extinction under low fertility",
        "r": 0.7,
        "x0": 0.6,
        "steps": 40,
        "description": "Reproduction rate below replacement (r < 1); population decays monotonically to 0.",
    },
    "carrying_capacity": {
        "name": "Smooth approach to carrying capacity",
        "r": 1.8,
        "x0": 0.1,
        "steps": 40,
        "description": "Moderate growth (1 < r < 2); monotone convergence to equilibrium x* = 1 - 1/r.",
    },
    "damped_overshoot": {
        "name": "Damped seasonal oscillations",
        "r": 2.7,
        "x0": 0.1,
        "steps": 40,
        "description": "Stronger feedback (2 < r < 3); alternating overshoot and undershoot damping toward x*.",
    },
    "two_year_cycle": {
        "name": "Stable two-generation cycle",
        "r": 3.2,
        "x0": 0.2,
        "steps": 50,
        "description": "Beyond first flip bifurcation (3 < r < 1+sqrt(6)); population alternates between high and low years.",
    },
    "chaotic_outbreaks": {
        "name": "Chaotic boom-and-bust dynamics",
        "r": 3.9,
        "x0": 0.3,
        "steps": 60,
        "description": "High reproductive rate (r = 3.9); aperiodic outbreaks sensitive to initial population size.",
    },
}


def population_scenario(
    scenario: str = "chaotic_outbreaks",
    r: float | None = None,
    x0: float | None = None,
    steps: int | None = None,
) -> dict:
    """Evaluate a biologically interpreted discrete population trajectory."""
    if scenario not in POPULATION_SCENARIOS:
        raise ValueError(f"Unknown scenario '{scenario}'. Available: {list(POPULATION_SCENARIOS)}")

    preset = POPULATION_SCENARIOS[scenario]
    r_val = float(preset["r"] if r is None else r)
    x0_val = float(preset["x0"] if x0 is None else x0)
    steps_val = int(preset["steps"] if steps is None else steps)

    orbit = trajectory(r=r_val, x0=x0_val, steps=steps_val)
    equilibrium = (1.0 - 1.0 / r_val) if r_val > 1.0 else 0.0

    return {
        "scenario": scenario,
        "name": preset["name"],
        "description": preset["description"],
        "r": r_val,
        "x0": x0_val,
        "steps": steps_val,
        "equilibrium": equilibrium,
        "equivalent_euler_ha": r_val - 1.0,
        "trajectory": [
            {"generation": n, "population": x_n}
            for n, x_n in enumerate(orbit)
        ],
    }
