"""Velocity-time curve and parameter sampling (SPEC section 6).

The shape is an asymmetric pulse: quadratic rise to ``peak_time`` (fast rise, as in
Han et al. 2021) followed by an exponential decay whose time constant is set so that
velocity is ~2% of peak at ``duration`` (slower decay). This reproduces the qualitative
gamma shape the PIV data shows; it is a reduced-order fit, not a gamma PDF fit.

# SneezeLab - Copyright (c) 2026 Tanaka Zinyengere and Snashco LLC.
# Licensed under the Apache License, Version 2.0 and the SneezeLab Ethical Use Addendum.
"""

from __future__ import annotations

import numpy as np

from sneezelab.parameters.registry import ParameterRegistry, registry

FloatArray = np.ndarray


def gamma_velocity_curve(
    t_ms: FloatArray | list[float],
    peak_velocity: float,
    peak_time_ms: float,
    duration_ms: float,
    rise_power: float = 2.0,
    decay_quarters: float = 4.0,
) -> FloatArray:
    """Velocity at each time in ``t_ms`` (milliseconds in, m/s out).

    Peaks exactly at ``peak_time_ms`` with value ``peak_velocity``, starts at 0,
    and has decayed to exp(-decay_quarters) of peak by ``duration_ms``.
    """
    t = np.asarray(t_ms, dtype=float)
    tp = max(float(peak_time_ms), 1e-6)
    duration = max(float(duration_ms), tp * 1.000001)
    tau = max((duration - tp) / max(decay_quarters, 0.5), 1e-6)

    rise = (np.clip(t, 0.0, None) / tp) ** rise_power
    decay = np.exp(-np.clip(t - tp, 0.0, None) / tau)
    shape = np.where(t <= tp, rise, decay)
    return np.clip(shape * float(peak_velocity), 0.0, None)


def velocity_curve(
    peak_velocity: float,
    peak_time_ms: float,
    duration_ms: float,
    dt_ms: float = 1.0,
    reg: ParameterRegistry | None = None,
) -> tuple[FloatArray, FloatArray]:
    """Sample the curve on a uniform grid from 0 to ``duration_ms``."""
    reg = reg or registry()
    t = np.arange(0.0, max(duration_ms, peak_time_ms) + dt_ms, dt_ms)
    v = gamma_velocity_curve(
        t,
        peak_velocity,
        peak_time_ms,
        duration_ms,
        rise_power=reg.value("rise_power"),
        decay_quarters=reg.value("decay_quarters"),
    )
    return t, v


def implied_volume_L(
    t_ms: FloatArray | list[float],
    velocity_ms: FloatArray | list[float],
    mouth_area_m2_value: float,
) -> float:
    """Exhaled volume implied by the curve: integral of v dt times mouth area."""
    t = np.asarray(t_ms, dtype=float) / 1000.0
    v = np.asarray(velocity_ms, dtype=float)
    if t.size < 2:
        return 0.0
    trap = 0.5 * float(np.sum((v[1:] + v[:-1]) * np.diff(t)))
    return trap * mouth_area_m2_value * 1000.0


def _truncated_normal(
    rng: np.random.Generator, mean: float, sd: float, low: float, high: float
) -> float:
    return float(np.clip(rng.normal(mean, sd), low, high))


def sample_peak_velocity(rng: np.random.Generator, reg: ParameterRegistry | None = None) -> float:
    """Sample peak velocity from the truncated normal fitted to the PIV ensemble."""
    reg = reg or registry()
    p = reg.params("peak_velocity")
    return _truncated_normal(rng, p["mean"], p["sd"], p["low"], p["high"])


def sample_duration(rng: np.random.Generator, reg: ParameterRegistry | None = None) -> float:
    """Sample sneeze duration in ms: lognormal, median 430 ms, clipped to 123-828 ms."""
    reg = reg or registry()
    p = reg.params("duration")
    sigma = float(p.get("sigma", 0.28))
    value = p["median"] * float(np.exp(rng.normal(0.0, sigma)))
    return float(np.clip(value, p["low"], p["high"]))


def sample_peak_time(rng: np.random.Generator, reg: ParameterRegistry | None = None) -> float:
    """Sample peak velocity time in ms: truncated normal, 5-50 ms."""
    reg = reg or registry()
    p = reg.params("peak_time")
    return _truncated_normal(rng, p["mean"], p["sd"], p["low"], p["high"])


def sample_spread_angles(
    rng: np.random.Generator, reg: ParameterRegistry | None = None
) -> tuple[float, float]:
    """Sample the vertical and horizontal airflow cone half-angles in degrees."""
    reg = reg or registry()
    out = []
    for name in ("spread_vertical", "spread_horizontal"):
        p = reg.params(name)
        out.append(_truncated_normal(rng, p["mean"], p["sd"], p["low"], p["high"]))
    return out[0], out[1]


def curve_checks(
    t_ms: FloatArray, velocity_ms: FloatArray, peak_time_ms: float
) -> dict[str, float | bool]:
    """Quick self-checks used by validation and warnings."""
    t = np.asarray(t_ms, dtype=float)
    v = np.asarray(velocity_ms, dtype=float)
    idx = int(np.argmax(v))
    peak = float(v[idx])
    return {
        "peak_velocity_ms": peak,
        "peak_location_ms": float(t[idx]),
        "peak_within_5_50ms": bool(5.0 <= t[idx] <= 50.0),
        "non_negative": bool(np.all(v >= 0.0)),
        "starts_near_zero": bool(peak > 0 and v[0] <= 0.02 * peak),
        "ends_near_zero": bool(peak > 0 and v[-1] <= 0.05 * peak),
        "peak_time_requested_ms": float(peak_time_ms),
    }
