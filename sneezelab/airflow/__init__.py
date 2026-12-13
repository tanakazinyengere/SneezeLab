"""Airflow layer: velocity-time curve, sampling and mouth geometry.

# SneezeLab - Copyright (c) 2026 Tanaka Zinyengere and Snashco LLC.
# Licensed under the Apache License, Version 2.0 and the SneezeLab Ethical Use Addendum.
"""

from sneezelab.airflow.geometry import head_direction, initial_cone, mouth_area_m2
from sneezelab.airflow.velocity import (
    gamma_velocity_curve,
    implied_volume_L,
    sample_duration,
    sample_peak_velocity,
    sample_peak_time,
    sample_spread_angles,
    velocity_curve,
)

__all__ = [
    "gamma_velocity_curve",
    "head_direction",
    "implied_volume_L",
    "initial_cone",
    "mouth_area_m2",
    "sample_duration",
    "sample_peak_time",
    "sample_peak_velocity",
    "sample_spread_angles",
    "velocity_curve",
]
