"""Mouth geometry and emission cone (SPEC section 6.2).

# SneezeLab - Copyright (c) 2026 Tanaka Zinyengere and Snashco LLC.
# Licensed under the Apache License, Version 2.0 and the SneezeLab Ethical Use Addendum.
"""

from __future__ import annotations

import math

import numpy as np

from sneezelab.models import Cone
from sneezelab.parameters.registry import ParameterRegistry, registry


def mouth_area_m2(
    mouth_width_m: float, height_ratio: float | None = None, reg: ParameterRegistry | None = None
) -> float:
    """Ellipse approximation of the open mouth.

    Assumption (documented, not measured): mouth height = height_ratio * mouth width,
    with height_ratio default 0.5. Area = pi * (w/2) * (h/2).
    """
    reg = reg or registry()
    ratio = reg.value("mouth_height_ratio") if height_ratio is None else height_ratio
    return float(math.pi * (mouth_width_m / 2.0) * (mouth_width_m * ratio / 2.0))


def head_direction(head_angle_deg: float) -> list[float]:
    """Unit forward vector. 0 deg = straight ahead (+z); positive = tilted down (-y)."""
    a = math.radians(float(head_angle_deg))
    return [0.0, -math.sin(a), math.cos(a)]


def initial_cone(
    origin: list[float] | None = None,
    direction: list[float] | None = None,
    vertical_deg: float = 15.1,
    horizontal_deg: float = 15.4,
) -> Cone:
    """Emission cone anchored at the mouth."""
    return Cone(
        origin_m=list(origin or [0.0, 0.0, 0.0]),
        direction=list(direction or [0.0, 0.0, 1.0]),
        vertical_deg=float(vertical_deg),
        horizontal_deg=float(horizontal_deg),
    )


def rotate_towards_down(vector: list[float], down_deg: float) -> list[float]:
    """Rotate a forward vector further down by ``down_deg`` around the lateral axis."""
    v = np.asarray(vector, dtype=float)
    a = math.radians(float(down_deg))
    forward, up = v[2], v[1]
    return [0.0, up * math.cos(a) - forward * math.sin(a), forward * math.cos(a) + up * math.sin(a)]
