"""Puff layer: turbulent cloud transport, evaporation, fallout and room effects.

# SneezeLab - Copyright (c) 2026 Tanaka Zinyengere and Snashco LLC.
# Licensed under the Apache License, Version 2.0 and the SneezeLab Ethical Use Addendum.
"""

from sneezelab.puff.bourouiba import puff_speed_ms, puff_trajectory, range_at
from sneezelab.puff.evaporation import evaporate_diameter, k_prime, nucleus_diameter_um
from sneezelab.puff.fallout import (
    airborne_fractions,
    cunningham_correction,
    is_fallen_out,
    settling_velocity_ms,
)
from sneezelab.puff.room import (
    apply_room_effects,
    ventilation_decay,
    wall_deposition,
    wind_advection,
)

__all__ = [
    "airborne_fractions",
    "apply_room_effects",
    "cunningham_correction",
    "evaporate_diameter",
    "is_fallen_out",
    "k_prime",
    "nucleus_diameter_um",
    "puff_speed_ms",
    "puff_trajectory",
    "range_at",
    "settling_velocity_ms",
    "ventilation_decay",
    "wall_deposition",
    "wind_advection",
]
