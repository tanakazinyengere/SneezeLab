"""SneezeLab package root.

Saving the World with each Sneeze.

# SneezeLab - Copyright (c) 2026 Tanaka Zinyengere and Snashco LLC.
# Licensed under the Apache License, Version 2.0 and the SneezeLab Ethical Use Addendum.
# Original work by Tanaka Zinyengere, Snashco LLC - https://github.com/tanakazinyengere/SneezeLab
"""

from __future__ import annotations

from sneezelab.config import DISCLAIMER, MOTTO, VERSION
from sneezelab.models import (
    DropletStats,
    Environment,
    Intervention,
    MonteCarloResult,
    PersonProfile,
    PuffTrajectory,
    SneezeInput,
    SneezeResult,
    Trigger,
    VelocityCurve,
)
from sneezelab.simulation.monte_carlo import monte_carlo
from sneezelab.simulation.sneeze import simulate

__all__ = [
    "DISCLAIMER",
    "MOTTO",
    "VERSION",
    "DropletStats",
    "Environment",
    "Intervention",
    "MonteCarloResult",
    "PersonProfile",
    "PuffTrajectory",
    "SneezeInput",
    "SneezeResult",
    "Trigger",
    "VelocityCurve",
    "monte_carlo",
    "simulate",
]

__version__ = VERSION


def export_unity(result: SneezeResult, path: str) -> dict:
    """Unity-format JSON export (lazy import keeps the root import light)."""
    from sneezelab.export.unity_export import export_unity as _export

    return _export(result, path)
