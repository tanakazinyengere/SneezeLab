"""Droplet formation: documented physics, NOT a CFD simulation in v1.

v1 uses an empirical size distribution. The real mechanism inside a sneeze is a
sheet of mucus that forms ligaments, which then break into droplets. The dimensionless
groups below are the ones a v2 CFD (Basilisk) solve would need; they are provided for
documentation and for anyone extending the model.

# SneezeLab - Copyright (c) 2026 Tanaka Zinyengere and Snashco LLC.
# Licensed under the Apache License, Version 2.0 and the SneezeLab Ethical Use Addendum.
"""

from __future__ import annotations

from sneezelab.parameters.registry import ParameterRegistry, registry

FORMATION_MODEL_V1 = "empirical_distribution"
FORMATION_MODEL_V2 = "cfd_basilisk"


def formation_model_name() -> str:
    """Which formation model this build uses."""
    return FORMATION_MODEL_V1


def dimotakis_velocity(delta_u: float, s: float = 0.65) -> float:
    """Dimotakis (2000) sheet-breakup edge velocity: u = 0.5 * du * (1 - sqrt(1 - s)).

    ``s`` is the sheet-to-gas density ratio (water/air is about 0.65 in the reference
    treatment). v1 documents this; it does not simulate breakup.
    """
    inside = max(1.0 - s, 0.0)
    return 0.5 * float(delta_u) * (1.0 - float(inside**0.5))


def weber_number(
    velocity_ms: float, diameter_m: float, density: float = 1.2, sigma: float = 0.072
) -> float:
    """We = rho * v^2 * d / sigma. Above ~12 the droplet breaks up."""
    return float(density * velocity_ms**2 * diameter_m / sigma)


def reynolds_number(
    velocity_ms: float,
    diameter_m: float,
    density: float = 1.2,
    mu: float | None = None,
    reg: ParameterRegistry | None = None,
) -> float:
    """Re = rho * v * d / mu."""
    reg = reg or registry()
    viscosity = reg.value("air_dynamic_viscosity") if mu is None else mu
    return float(density * velocity_ms * diameter_m / viscosity)


def breakup_regime(weber: float) -> str:
    """Qualitative regime label for documentation only."""
    if weber < 12:
        return "stable droplet"
    if weber < 50:
        return "bag breakup"
    return "catastrophic breakup"
