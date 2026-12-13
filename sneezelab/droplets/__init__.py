"""Droplets layer: size distributions, velocities, classes, formation notes.

# SneezeLab - Copyright (c) 2026 Tanaka Zinyengere and Snashco LLC.
# Licensed under the Apache License, Version 2.0 and the SneezeLab Ethical Use Addendum.
"""

from sneezelab.droplets.ballistic import track_droplets
from sneezelab.droplets.distributions import (
    droplet_class,
    droplet_stats,
    sample_diameters,
    sample_droplet_velocities,
)
from sneezelab.droplets.formation import (
    dimotakis_velocity,
    formation_model_name,
    reynolds_number,
    weber_number,
)

__all__ = [
    "dimotakis_velocity",
    "droplet_class",
    "droplet_stats",
    "formation_model_name",
    "reynolds_number",
    "sample_diameters",
    "sample_droplet_velocities",
    "track_droplets",
    "weber_number",
]
