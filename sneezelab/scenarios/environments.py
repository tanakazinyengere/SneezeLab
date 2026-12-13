"""Environment resolution: humidity labels, ventilation and room box.

# SneezeLab - Copyright (c) 2026 Tanaka Zinyengere and Snashco LLC.
# Licensed under the Apache License, Version 2.0 and the SneezeLab Ethical Use Addendum.
"""

from __future__ import annotations

from sneezelab.models import Environment
from sneezelab.parameters.registry import ParameterRegistry, registry
from sneezelab.puff.room import air_changes_per_hour as _ach


def humidity_label_for(
    relative_humidity_pct: float, reg: ParameterRegistry | None = None
) -> str:
    """'dry' below 30% RH, 'humid' above 60% RH, otherwise 'normal'."""
    reg = reg or registry()
    if relative_humidity_pct < reg.value("humidity_dry_threshold"):
        return "dry"
    if relative_humidity_pct > reg.value("humidity_humid_threshold"):
        return "humid"
    return "normal"


def air_changes_per_hour_for(
    environment: Environment, reg: ParameterRegistry | None = None
) -> float:
    """Air changes per hour, explicit value first, otherwise the label default."""
    return _ach(environment, reg)


def resolve_environment(
    environment: Environment | None = None, reg: ParameterRegistry | None = None
) -> Environment:
    """Fill in the derived labels (humidity label, ACH) without mutating the caller."""
    environment = environment or Environment()
    updates: dict[str, object] = {
        "humidity_label": environment.humidity_label
        or humidity_label_for(environment.relative_humidity_pct, reg),
    }
    if environment.air_changes_per_hour is None:
        updates["air_changes_per_hour"] = air_changes_per_hour_for(environment, reg)
    return environment.model_copy(update=updates)


def room_box_from_volume(
    room_volume_m3: float | None,
) -> tuple[float, float, float] | None:
    """Cube assumption for a room given only its volume. Documented simplification."""
    if not room_volume_m3:
        return None
    side = float(room_volume_m3) ** (1.0 / 3.0)
    return (side, side, side)
