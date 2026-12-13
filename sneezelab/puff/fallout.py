"""Discrete fallout, Stokes settling and the airborne-fraction curve.

v1 implements DISCRETE fallout only: a droplet stays in the cloud until its settling
distance exceeds the cloud radius, then it is removed from the airborne population.
Continuous (turbulent sedimentation) fallout is a documented v2 TODO.

Settling uses Stokes' law with the Cunningham slip correction for small droplets:

    v_s = rho_p * D^2 * g * Cc / (18 * mu)
    Cc  = 1 + (2*lambda/D) * (1.257 + 0.4 * exp(-1.1*D/(2*lambda)))

# SneezeLab - Copyright (c) 2026 Tanaka Zinyengere and Snashco LLC.
# Licensed under the Apache License, Version 2.0 and the SneezeLab Ethical Use Addendum.
"""

from __future__ import annotations

import numpy as np

from sneezelab.parameters.registry import ParameterRegistry, registry
from sneezelab.puff.evaporation import evaporate_diameter

SETTLING_CAP_MS = 10.0


def cunningham_correction(
    diameter_um: np.ndarray | float, reg: ParameterRegistry | None = None
) -> np.ndarray | float:
    """Cunningham slip correction factor Cc (dimensionless)."""
    reg = reg or registry()
    d_m = np.maximum(np.asarray(diameter_um, dtype=float) * 1e-6, 1e-9)
    lam = reg.value("air_mean_free_path")
    return 1.0 + (2.0 * lam / d_m) * (1.257 + 0.4 * np.exp(-1.1 * d_m / (2.0 * lam)))


def settling_velocity_ms(
    diameter_um: np.ndarray | float, reg: ParameterRegistry | None = None
) -> np.ndarray | float:
    """Terminal settling velocity in m/s (Stokes + Cunningham, capped for large drops)."""
    reg = reg or registry()
    d_m = np.maximum(np.asarray(diameter_um, dtype=float) * 1e-6, 1e-9)
    rho = reg.value("droplet_density")
    mu = reg.value("air_dynamic_viscosity")
    g = reg.value("gravity")
    cc = cunningham_correction(diameter_um, reg)
    v = rho * d_m**2 * g * cc / (18.0 * mu)
    return np.clip(v, 0.0, SETTLING_CAP_MS)


def is_fallen_out(
    diameter_um: float,
    cloud_speed_ms: float,
    t_s: float,
    reg: ParameterRegistry | None = None,
) -> bool:
    """Discrete fallout test: has the droplet detrained from the cloud?"""
    v_s = float(settling_velocity_ms(diameter_um, reg))
    if v_s >= 0.5 * max(cloud_speed_ms, 1e-6):
        return True
    return bool(v_s * max(t_s, 0.0) > 0.05 and v_s > 0.05)


def airborne_fractions(
    t_s: np.ndarray | list[float],
    diameters_um: np.ndarray,
    weights: np.ndarray,
    radius_m: np.ndarray,
    relative_humidity_pct: float = 45.0,
    temperature_C: float = 20.0,
    reg: ParameterRegistry | None = None,
) -> tuple[np.ndarray, np.ndarray]:
    """Fraction of the injected droplets (count-weighted) still airborne, over time.

    Returns ``(airborne, deposited)`` arrays aligned with ``t_s``. Evaporating in dry
    air shrinks droplets, which lowers their settling speed and keeps more of them
    airborne - the dry > humid effect reported by Liu et al.
    """
    reg = reg or registry()
    t = np.clip(np.asarray(t_s, dtype=float), 0.0, None)
    d0 = np.asarray(diameters_um, dtype=float).reshape(-1, 1)
    w = np.asarray(weights, dtype=float).reshape(-1)

    d_now = np.asarray(
        evaporate_diameter(d0, t.reshape(1, -1), relative_humidity_pct, temperature_C, reg)
    )
    v_s = np.asarray(settling_velocity_ms(d_now, reg))
    drop = v_s * t.reshape(1, -1)
    radius = np.clip(np.asarray(radius_m, dtype=float).reshape(1, -1), 0.01, None)

    fallen = drop > radius
    fallen = np.maximum.accumulate(fallen, axis=1)
    airborne = w @ np.where(fallen, 0.0, 1.0)
    return airborne, 1.0 - airborne


def airborne_at(
    t_query_s: float,
    diameters_um: np.ndarray,
    weights: np.ndarray,
    radius_at_query_m: float,
    relative_humidity_pct: float = 45.0,
    temperature_C: float = 20.0,
    reg: ParameterRegistry | None = None,
) -> float:
    """Convenience wrapper: airborne fraction at one time."""
    airborne, _ = airborne_fractions(
        [t_query_s],
        diameters_um,
        weights,
        np.array([radius_at_query_m]),
        relative_humidity_pct,
        temperature_C,
        reg,
    )
    return float(airborne[0])
