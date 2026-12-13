"""Scenarios: named presets, masks and environments.

# SneezeLab - Copyright (c) 2026 Tanaka Zinyengere and Snashco LLC.
# Licensed under the Apache License, Version 2.0 and the SneezeLab Ethical Use Addendum.
"""

from sneezelab.scenarios.environments import (
    air_changes_per_hour_for,
    resolve_environment,
)
from sneezelab.scenarios.masks import apply_intervention, intervention_factors
from sneezelab.scenarios.presets import PRESET_WARNINGS, get_preset, list_presets, preset_names

__all__ = [
    "PRESET_WARNINGS",
    "air_changes_per_hour_for",
    "apply_intervention",
    "get_preset",
    "intervention_factors",
    "list_presets",
    "preset_names",
    "resolve_environment",
]
