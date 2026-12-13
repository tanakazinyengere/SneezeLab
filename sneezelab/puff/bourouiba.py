"""Bourouiba / Liu turbulent puff as a reduced-order model (SPEC section 8.1).

Implementation of the puff scalings:

    s(t)   = (s0^4 + k4 * t)^(1/4)        # momentum-conserving puff, z ~ t^(1/4)
    zc(t)  = z_inj - z_vo + s(t)          # virtual-origin corrected centre
    R(t)   = alpha * s(t)
    zmax   = zc + alpha * s(t)

CRITICAL: ``zmax`` is a LOWER BOUND for the farthest reach, never a hard maximum.
Turbulent realisations routinely exceed it.

# SneezeLab - Copyright (c) 2026 Tanaka Zinyengere and Snashco LLC.
# Licensed under the Apache License, Version 2.0 and the SneezeLab Ethical Use Addendum.
"""

from __future__ import annotations

import numpy as np

from sneezelab.parameters.registry import ParameterRegistry, registry

REFERENCE_PEAK_VELOCITY = 15.9


def growth_constant(
    peak_velocity_ms: float,
    exhaled_volume_L: float = 1.0,
    drag_C: float | None = None,
    reg: ParameterRegistry | None = None,
) -> float:
    """Effective growth constant k4, scaled by peak velocity and exhaled volume."""
    reg = reg or registry()
    c = reg.value("drag_C") if drag_C is None else drag_C
    peak_scale = float(np.clip(peak_velocity_ms / REFERENCE_PEAK_VELOCITY, 0.2, 2.0)) ** 1.4
    volume_scale = float(np.clip(exhaled_volume_L, 0.2, 2.0)) ** 0.2
    return reg.value("growth_k4") * (1.0 - c) * peak_scale * volume_scale


def puff_trajectory(
    t_s: np.ndarray | list[float],
    peak_velocity_ms: float,
    exhaled_volume_L: float = 1.0,
    alpha: float | None = None,
    C: float | None = None,
    reg: ParameterRegistry | None = None,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Return (centre_m, radius_m, max_extent_m) along the path (+z is forward)."""
    reg = reg or registry()
    alpha = reg.value("entrainment_alpha") if alpha is None else alpha
    z_vo = reg.value("virtual_origin_distance")
    z_inj = reg.value("injection_distance")
    k4 = growth_constant(peak_velocity_ms, exhaled_volume_L, C, reg)

    t = np.clip(np.asarray(t_s, dtype=float), 0.0, None)
    s = np.power(z_vo**4 + k4 * t, 0.25)
    centre = z_inj - z_vo + s
    radius = alpha * s
    max_extent = centre + radius
    return centre, radius, max_extent


def puff_speed_ms(
    t_s: float,
    peak_velocity_ms: float,
    exhaled_volume_L: float = 1.0,
    C: float | None = None,
    reg: ParameterRegistry | None = None,
) -> float:
    """Centre-of-mass speed d(zc)/dt of the puff at time ``t_s``."""
    reg = reg or registry()
    z_vo = reg.value("virtual_origin_distance")
    k4 = growth_constant(peak_velocity_ms, exhaled_volume_L, C, reg)
    s = float((z_vo**4 + k4 * max(float(t_s), 1e-9)) ** 0.25)
    return float(0.25 * k4 / max(s**3, 1e-12))


def range_at(
    peak_velocity_ms: np.ndarray | float,
    exhaled_volume_L: float = 1.0,
    t_s: float | None = None,
    reg: ParameterRegistry | None = None,
) -> np.ndarray:
    """Vectorised puff extent at a given time - used for range percentiles."""
    reg = reg or registry()
    t = reg.value("simulation_end_time") if t_s is None else t_s
    peaks = np.asarray(peak_velocity_ms, dtype=float)
    out = np.empty_like(peaks, dtype=float)
    flat = peaks.reshape(-1)
    flat_out = out.reshape(-1)
    for i, peak in enumerate(flat):
        _, _, extent = puff_trajectory(
            np.array([t]), float(peak), exhaled_volume_L, reg=reg
        )
        flat_out[i] = float(extent[0])
    return out
