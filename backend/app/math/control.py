"""Feedback stabilization of unstable fixed points in the chaotic logistic map.

Part III (Block C): Population Modeling, Universality & Chaos Control.
Model: x_{n+1} = f_r(x_n) + u_n,  u_n = k * (x_n - x*).
"""
from __future__ import annotations

from math import isfinite, log
from .logistic import logistic_map, derivative
from .validation import validate_r, validate_x


def target_equilibrium(r: float, target: str = "nonzero") -> float:
    """Return equilibrium state x* for feedback stabilization."""
    validate_r(r)
    if target == "zero":
        return 0.0
    if target == "nonzero":
        if r <= 1.0:
            raise ValueError("Nonzero equilibrium x* = 1 - 1/r lies in (0, 1] only for r > 1")
        return 1.0 - 1.0 / r
    raise ValueError("target must be 'nonzero' or 'zero'")


def control_stability_range(r: float, target: str = "nonzero") -> dict:
    """Analytical local stability interval for gain k in u_n = k * (x_n - x*).

    Controlled multiplier: mu_ctrl = f'_r(x*) + k.
    Local asymptotic stability holds iff |f'_r(x*) + k| < 1:
        -1 - f'_r(x*) < k < 1 - f'_r(x*).
    """
    x_star = target_equilibrium(r, target=target)
    base_multiplier = derivative(x_star, r)
    k_min = -1.0 - base_multiplier
    k_max = 1.0 - base_multiplier
    k_optimal = -base_multiplier  # Deadbeat gain: mu_ctrl = 0

    return {
        "r": float(r),
        "target": target,
        "x_star": x_star,
        "uncontrolled_multiplier": base_multiplier,
        "uncontrolled_stable": abs(base_multiplier) < 1.0,
        "k_min": k_min,
        "k_max": k_max,
        "k_optimal_deadbeat": k_optimal,
        "stability_interval": [k_min, k_max],
    }


def simulate_chaos_control(
    r: float = 3.9,
    x0: float = 0.3,
    k: float = 1.9,
    steps: int = 80,
    control_start: int = 20,
    mode: str = "local",
    activation_radius: float = 0.15,
    target: str = "nonzero",
    settling_tolerance: float = 1e-4,
) -> dict:
    """Simulate proportional feedback control x_{n+1} = f_r(x_n) + u_n.

    Modes:
        - 'global': applies u_n = k*(x_n - x*) on every step n >= control_start.
          May push x_{n+1} outside [0, 1] if x_n is far from x*.
        - 'local': OGY-style neighborhood activation; applies u_n = k*(x_n - x*)
          for n >= control_start only when |x_n - x*| < activation_radius and
          the controlled next state stays inside [0, 1].
    """
    validate_r(r)
    validate_x(x0)
    if isinstance(k, bool) or not isinstance(k, (int, float)) or not isfinite(k):
        raise ValueError("k must be a finite real number")
    if isinstance(steps, bool) or not isinstance(steps, int) or not 1 <= steps <= 5000:
        raise ValueError("steps must be an integer in [1, 5000]")
    if isinstance(control_start, bool) or not isinstance(control_start, int) or not 0 <= control_start <= steps:
        raise ValueError("control_start must be an integer in [0, steps]")
    if mode not in ("global", "local"):
        raise ValueError("mode must be 'global' or 'local'")
    if not isfinite(activation_radius) or not 0.0 < activation_radius <= 1.0:
        raise ValueError("activation_radius must be in (0, 1]")
    if not isfinite(settling_tolerance) or not 0.0 < settling_tolerance <= 0.1:
        raise ValueError("settling_tolerance must be in (0, 0.1]")

    stability_info = control_stability_range(r, target=target)
    x_star = stability_info["x_star"]
    controlled_multiplier = stability_info["uncontrolled_multiplier"] + float(k)
    locally_stable = abs(controlled_multiplier) < 1.0

    x = float(x0)
    x_uncontrolled = float(x0)
    escaped_domain = False
    escape_step = None
    first_engaged_step = None
    total_control_effort = 0.0
    log_deriv_sum = 0.0
    active_log_steps = 0

    samples: list[dict] = []

    for n in range(steps + 1):
        distance = abs(x - x_star)
        u_n = 0.0
        engaged = False

        if n >= control_start and not escaped_domain:
            candidate_u = float(k) * (x - x_star)
            if mode == "global":
                u_n = candidate_u
                engaged = True
            else:
                candidate_next = logistic_map(x, r) + candidate_u
                if distance < activation_radius and 0.0 <= candidate_next <= 1.0:
                    u_n = candidate_u
                    engaged = True

        if engaged and first_engaged_step is None:
            first_engaged_step = n

        samples.append({
            "step": n,
            "x_controlled": x if isfinite(x) else None,
            "x_uncontrolled": x_uncontrolled,
            "control_input": u_n,
            "control_engaged": engaged,
            "distance_to_target": distance if isfinite(distance) else None,
        })

        if n == steps:
            break

        if not escaped_domain:
            eff_slope = abs(derivative(x, r) + (float(k) if engaged else 0.0))
            if eff_slope > 0.0:
                log_deriv_sum += log(eff_slope)
                active_log_steps += 1

            total_control_effort += abs(u_n)
            x_next = logistic_map(x, r) + u_n

            if not isfinite(x_next) or not (0.0 <= x_next <= 1.0):
                escaped_domain = True
                escape_step = n + 1
                x = x_next
            else:
                x = x_next

        x_uncontrolled = logistic_map(x_uncontrolled, r)

    # Settling step: earliest n >= control_start from which |x_m - x*| < tol for all m >= n.
    settling_step = None
    if not escaped_domain:
        for n in range(control_start, steps + 1):
            if all(
                row["distance_to_target"] is not None
                and row["distance_to_target"] < settling_tolerance
                for row in samples[n:]
            ):
                settling_step = n
                break

    effective_lyapunov = (
        log_deriv_sum / active_log_steps if active_log_steps > 0 else None
    )
    theoretical_controlled_lyapunov = (
        log(abs(controlled_multiplier)) if abs(controlled_multiplier) > 0.0 else None
    )

    return {
        "r": float(r),
        "x0": float(x0),
        "k": float(k),
        "mode": mode,
        "target": target,
        "x_star": x_star,
        "control_start": control_start,
        "activation_radius": activation_radius if mode == "local" else None,
        "stability_interval": stability_info["stability_interval"],
        "controlled_multiplier": controlled_multiplier,
        "locally_stable_by_linearization": locally_stable,
        "escaped_domain": escaped_domain,
        "escape_step": escape_step,
        "first_engaged_step": first_engaged_step,
        "settling_step": settling_step,
        "final_distance": samples[-1]["distance_to_target"],
        "total_control_effort": total_control_effort,
        "effective_lyapunov": effective_lyapunov,
        "theoretical_controlled_lyapunov": theoretical_controlled_lyapunov,
        "samples": samples,
        "interpretation": (
            "Linear feedback shifts the equilibrium multiplier from f'(x*) to "
            "f'(x*) + k. Local neighborhood activation waits for ergodic chaos "
            "to enter |x_n - x*| < activation_radius, avoiding domain escape."
        ),
    }


def control_gain_sweep(
    r: float = 3.9,
    x0: float = 0.3,
    k_min: float = 0.5,
    k_max: float = 3.2,
    k_count: int = 55,
    steps: int = 120,
    control_start: int = 20,
    mode: str = "local",
    activation_radius: float = 0.15,
) -> dict:
    """Sweep feedback gain k and record stabilization success, multiplier, and settling step."""
    validate_r(r)
    validate_x(x0)
    if not (isfinite(k_min) and isfinite(k_max) and k_min < k_max):
        raise ValueError("k_min and k_max must be finite with k_min < k_max")
    if isinstance(k_count, bool) or not isinstance(k_count, int) or not 2 <= k_count <= 500:
        raise ValueError("k_count must be an integer in [2, 500]")

    bounds = control_stability_range(r, target="nonzero")
    k_values = [k_min + (k_max - k_min) * i / (k_count - 1) for i in range(k_count)]
    records = []

    for k_val in k_values:
        sim = simulate_chaos_control(
            r=r,
            x0=x0,
            k=k_val,
            steps=steps,
            control_start=control_start,
            mode=mode,
            activation_radius=activation_radius,
        )
        records.append({
            "k": k_val,
            "controlled_multiplier": sim["controlled_multiplier"],
            "abs_multiplier": abs(sim["controlled_multiplier"]),
            "theoretically_stable": sim["locally_stable_by_linearization"],
            "stabilized": (
                not sim["escaped_domain"]
                and sim["final_distance"] is not None
                and sim["final_distance"] < 1e-4
            ),
            "escaped_domain": sim["escaped_domain"],
            "settling_step": sim["settling_step"],
            "total_control_effort": sim["total_control_effort"],
            "effective_lyapunov": sim["effective_lyapunov"],
        })

    return {
        "r": float(r),
        "x0": float(x0),
        "mode": mode,
        "analytical_stability_interval": bounds["stability_interval"],
        "k_optimal_deadbeat": bounds["k_optimal_deadbeat"],
        "records": records,
    }
