"""Lagrangian ballistic tracking of individual droplets (deposition footprint).

The puff model tracks the carrier cloud; this module tracks the droplets
themselves. Each sampled droplet is launched from mouth height inside the
measured droplet cone, then integrated under Stokes drag relative to the
ambient air (wind included), gravity and D^2-law evaporation. The drag
relaxation time uses the same Cunningham-corrected Stokes law as the fallout
model, capped so the terminal velocity matches ``SETTLING_CAP_MS``.

Integration is exact per step for constant drag/gravity (exponential
integrator), so it stays stable for sub-micron droplets whose relaxation
time is microseconds. Landing distances are horizontal distances from the
point below the mouth. This is a reduced-order model: no turbulence, no
droplet-droplet interaction, no resuspension.

# SneezeLab - Copyright (c) 2026 Tanaka Zinyengere and Snashco LLC.
# Licensed under the Apache License, Version 2.0 and the SneezeLab Ethical Use Addendum.
"""

from __future__ import annotations

import math

import numpy as np

from sneezelab.models import Environment
from sneezelab.parameters.registry import ParameterRegistry, registry
from sneezelab.puff.evaporation import evaporate_diameter
from sneezelab.puff.fallout import SETTLING_CAP_MS, cunningham_correction

#: Cap on tracked droplets per call; larger samples are stride-subsampled.
MAX_TRACKED = 4000


def _relaxation_time_s(
    diameter_um: np.ndarray, reg: ParameterRegistry
) -> np.ndarray:
    """Aerodynamic relaxation time tau = rho_p * D^2 * Cc / (18 * mu), seconds."""
    d_m = np.maximum(np.asarray(diameter_um, dtype=float) * 1e-6, 1e-9)
    rho = reg.value("droplet_density")
    mu = reg.value("air_dynamic_viscosity")
    cc = np.asarray(cunningham_correction(np.asarray(diameter_um, dtype=float), reg))
    tau = rho * d_m**2 * cc / (18.0 * mu)
    # Cap terminal velocity g*tau at the fallout model's settling cap.
    return np.minimum(tau, SETTLING_CAP_MS / reg.value("gravity"))


def track_droplets(
    diameters_um: np.ndarray,
    velocities_ms: np.ndarray,
    *,
    rng: np.random.Generator,
    environment: Environment | None = None,
    reg: ParameterRegistry | None = None,
    t_end_s: float = 10.0,
    dt_s: float = 0.05,
    launch_height_m: float | None = None,
) -> dict[str, object]:
    """Fly every droplet from the mouth to the ground (or ``t_end_s``).

    Returns landing statistics: radial landing-distance percentiles over the
    droplets that landed, the airborne fraction at ``t_end_s``, and per-class
    (small <5 um, mid 5-100 um, large >100 um) landed fractions and median
    landing distances (``None`` where a class never lands).
    """
    reg = reg or registry()
    environment = environment or Environment()
    d0 = np.asarray(diameters_um, dtype=float).reshape(-1)
    v0 = np.asarray(velocities_ms, dtype=float).reshape(-1)
    if d0.size == 0:
        raise ValueError("track_droplets needs at least one droplet.")
    if v0.size != d0.size:
        raise ValueError("diameters and velocities must have the same length.")

    # Stride-subsample oversized populations (deterministic, keeps ordering).
    if d0.size > MAX_TRACKED:
        idx = np.linspace(0, d0.size - 1, MAX_TRACKED).astype(int)
        d0, v0 = d0[idx], v0[idx]
    n = d0.size

    height0 = float(reg.value("mouth_height_m")) if launch_height_m is None else float(
        launch_height_m
    )
    half_cone = math.radians(float(reg.value("droplet_cone")) / 2.0)
    cos_theta = rng.uniform(math.cos(half_cone), 1.0, n)
    sin_theta = np.sqrt(np.clip(1.0 - cos_theta**2, 0.0, None))
    azimuth = rng.uniform(0.0, 2.0 * math.pi, n)

    # Axes: fwd = puff +z, lat = x, hgt = y.
    vel = np.stack(
        [
            v0 * sin_theta * np.cos(azimuth),  # lat
            v0 * sin_theta * np.sin(azimuth),  # hgt
            v0 * cos_theta,  # fwd
        ],
        axis=1,
    )
    pos = np.zeros((n, 3))
    pos[:, 1] = height0

    air = np.array(
        [
            environment.wind_speed_ms * math.sin(math.radians(environment.wind_direction_deg)),
            0.0,
            environment.wind_speed_ms * math.cos(math.radians(environment.wind_direction_deg)),
        ]
    )
    g_vec = np.array([0.0, -float(reg.value("gravity")), 0.0])

    flying = np.ones(n, dtype=bool)
    landed_dist = np.full(n, np.nan)
    landed_time = np.full(n, np.nan)
    steps = max(int(round(t_end_s / dt_s)), 1)

    for step in range(steps):
        if not flying.any():
            break
        t_now = (step + 1) * dt_s
        d_now = np.asarray(
            evaporate_diameter(
                d0,
                t_now,
                environment.relative_humidity_pct,
                environment.temperature_C,
                reg,
            ),
            dtype=float,
        )
        tau = _relaxation_time_s(d_now, reg)
        decay = np.exp(-dt_s / np.maximum(tau, 1e-12))
        # Exact step for du/dt = (air - u)/tau + g with constant coefficients.
        u_star = air + g_vec * tau[:, None]
        du = vel - u_star
        new_pos = pos + u_star * dt_s + du * (tau[:, None] * (1.0 - decay[:, None]))
        new_vel = u_star + du * decay[:, None]

        crossed = flying & (new_pos[:, 1] <= 0.0) & (pos[:, 1] > 0.0)
        if crossed.any():
            frac = pos[crossed, 1] / np.maximum(pos[crossed, 1] - new_pos[crossed, 1], 1e-12)
            land_pos = pos[crossed] + frac[:, None] * (new_pos[crossed] - pos[crossed])
            who = np.flatnonzero(crossed)
            landed_dist[who] = np.hypot(land_pos[:, 0], land_pos[:, 2])
            landed_time[who] = step * dt_s + frac * dt_s
            flying[who] = False
        pos = np.where(flying[:, None], new_pos, pos)
        vel = np.where(flying[:, None], new_vel, vel)

    landed = np.isfinite(landed_dist)
    small_split = float(reg.value("small_mid_split"))
    mid_split = float(reg.value("mid_large_split"))

    def _class_stats(mask: np.ndarray) -> tuple[float, float | None]:
        frac_landed = float(np.mean(landed[mask])) if mask.any() else 0.0
        dists = landed_dist[mask & landed]
        med = float(np.median(dists)) if dists.size else None
        return frac_landed, med

    classes = {
        "small": d0 < small_split,
        "mid": (d0 >= small_split) & (d0 <= mid_split),
        "large": d0 > mid_split,
    }
    out: dict[str, object] = {
        "n_tracked": int(n),
        "fraction_airborne_at_end": float(np.mean(~landed)),
        "landing_p50_m": float(np.median(landed_dist[landed])) if landed.any() else None,
        "landing_p90_m": float(np.percentile(landed_dist[landed], 90)) if landed.any() else None,
        "landing_max_m": float(np.max(landed_dist[landed])) if landed.any() else None,
        "per_class": {},
    }
    for name, mask in classes.items():
        frac_landed, med = _class_stats(mask)
        out["per_class"][name] = {  # type: ignore[index]
            "n": int(mask.sum()),
            "fraction_landed": frac_landed,
            "landing_median_m": med,
        }
    return out
