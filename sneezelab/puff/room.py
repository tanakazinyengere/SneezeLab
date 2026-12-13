"""Room / environment effects: ventilation decay, wind advection, wall deposition.

# SneezeLab - Copyright (c) 2026 Tanaka Zinyengere and Snashco LLC.
# Licensed under the Apache License, Version 2.0 and the SneezeLab Ethical Use Addendum.
"""

from __future__ import annotations

import math

import numpy as np

from sneezelab.models import Environment
from sneezelab.parameters.registry import ParameterRegistry, registry

ACH_BY_LABEL = {
    "still": "ach_still",
    "poor": "ach_poor",
    "normal": "ach_normal",
    "well_ventilated": "ach_well_ventilated",
    "outdoor": "ach_outdoor",
}


def air_changes_per_hour(
    environment: Environment, reg: ParameterRegistry | None = None
) -> float:
    """Air changes per hour for this environment (explicit value wins)."""
    reg = reg or registry()
    if environment.air_changes_per_hour is not None:
        return float(environment.air_changes_per_hour)
    return reg.value(ACH_BY_LABEL[environment.ventilation_label])


def ventilation_decay(
    air_changes_per_hour_value: float,
    t_s: np.ndarray | float,
) -> np.ndarray | float:
    """Exponential dilution of airborne concentration: exp(-ACH * t / 3600)."""
    t = np.clip(np.asarray(t_s, dtype=float), 0.0, None)
    return np.exp(-float(air_changes_per_hour_value) * t / 3600.0)


def wind_advection(
    wind_speed_ms: float, wind_direction_deg: float, t_s: np.ndarray | float
) -> np.ndarray:
    """Horizontal displacement (x, y, z) carried by the wind over ``t_s`` seconds."""
    t = np.clip(np.asarray(t_s, dtype=float), 0.0, None)
    a = math.radians(float(wind_direction_deg))
    distance = float(wind_speed_ms) * t
    return np.stack([distance * math.sin(a), np.zeros_like(t), distance * math.cos(a)], axis=-1)


def wall_deposition(distance_to_wall_m: float, radius_m: float = 0.0) -> bool:
    """True when the puff touches a wall (and therefore deposits there)."""
    return bool(distance_to_wall_m - radius_m <= 0.0)


def apply_room_effects(
    t_s: np.ndarray,
    centre_m: np.ndarray,
    radius_m: np.ndarray,
    environment: Environment,
    room_dims_m: tuple[float, float, float] | None = None,
    reg: ParameterRegistry | None = None,
) -> dict[str, object]:
    """Apply ventilation, wind and wall contact to a puff trajectory.

    With no room given the space is treated as infinite / outdoor.
    """
    reg = reg or registry()
    ach = air_changes_per_hour(environment, reg)
    decay = np.asarray(ventilation_decay(ach, t_s))
    offset = wind_advection(environment.wind_speed_ms, environment.wind_direction_deg, t_s)
    world = np.asarray(centre_m, dtype=float).reshape(-1, 1) if np.ndim(centre_m) == 1 else centre_m
    # Treat the trajectory as a forward (+z) path; wind adds horizontal drift.
    forward = np.stack([np.zeros_like(t_s), np.zeros_like(t_s), np.asarray(centre_m, dtype=float)], axis=-1)
    world = forward + offset

    wall_hit = False
    if room_dims_m is not None:
        length = float(room_dims_m[0])
        wall_hit = bool(np.any(world[:, 2] + np.asarray(radius_m) >= length))

    return {
        "world_centre_m": world.tolist(),
        "ventilation_decay": decay.tolist(),
        "air_changes_per_hour": ach,
        "wind_offset_m": offset.tolist(),
        "wall_hit": wall_hit,
        "infinite_room": room_dims_m is None,
    }
