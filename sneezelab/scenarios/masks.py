"""Mask, hand, elbow, tissue and head-angle interventions (SPEC section 9).

All mask factors are SCENARIO MULTIPLIERS fitted to Pendar & Pascoa results. They are
not measured filtration efficiencies, and N95 does not mean 95% protection. Filtration
is a different quantity from sneeze-range reduction.

# SneezeLab - Copyright (c) 2026 Tanaka Zinyengere and Snashco LLC.
# Licensed under the Apache License, Version 2.0 and the SneezeLab Ethical Use Addendum.
"""

from __future__ import annotations

import math

from sneezelab.models import Intervention, SneezeResult
from sneezelab.parameters.registry import ParameterRegistry, registry

MASK_SPREAD_KEYS = {
    "cloth": "cloth_spread",
    "surgical": "surgical_spread",
    "n95": "n95_spread",
}
MASK_LEAK_KEYS = {
    "cloth": "cloth_leak",
    "surgical": "surgical_leak",
    "n95": "n95_leak",
}
MASK_RANGE_KEYS = {
    "cloth": "cloth_range",
    "surgical": "surgical_range",
    "n95": "n95_range",
    "hand": "hand_range",
    "elbow": "elbow_range",
}
MASK_DIRECTION_KEYS = {
    "hand": "hand_direction_down",
    "elbow": "elbow_direction_down",
}


def intervention_factors(
    intervention: Intervention, reg: ParameterRegistry | None = None
) -> dict[str, float]:
    """Range multiplier, spread multiplier, leak fraction and direction tilt."""
    reg = reg or registry()
    mask = intervention.mask
    range_mult = reg.value(MASK_RANGE_KEYS.get(mask, "none_range"))
    spread_mult = reg.value(MASK_SPREAD_KEYS.get(mask, "none_range"))
    leak = reg.value(MASK_LEAK_KEYS.get(mask, "none_range"))
    down_deg = reg.value(MASK_DIRECTION_KEYS.get(mask, "none_range"))

    if mask == "none" and intervention.head_bent:
        range_mult *= reg.value("head_bent_range")
        down_deg = max(down_deg, reg.value("head_bent_angle"))

    angle = abs(float(intervention.head_angle_deg))
    range_mult *= math.cos(math.radians(min(angle, 90.0)))

    if intervention.tissue:
        range_mult *= reg.value("tissue_range")

    return {
        "range_multiplier": float(max(range_mult, 0.02)),
        "spread_multiplier": float(spread_mult),
        "leak_fraction": float(leak),
        "direction_down_deg": float(down_deg),
    }


def _scale(values: list[float], factor: float) -> list[float]:
    return [float(v) * factor for v in values]


def apply_intervention(
    result: SneezeResult,
    intervention: Intervention | None = None,
    reg: ParameterRegistry | None = None,
) -> SneezeResult:
    """Return a copy of ``result`` with the intervention applied.

    Range scales linearly, incidence area scales with the square of the range
    multiplier, and the leak fraction is recorded so games can model sideways escape.
    """
    reg = reg or registry()
    intervention = intervention or result.input.intervention
    factors = intervention_factors(intervention, reg)
    mult = factors["range_multiplier"]

    out = result.model_copy(deep=True)
    out.input.intervention = intervention
    puff = out.puff
    puff.centre_m = _scale(puff.centre_m, mult)
    puff.radius_m = _scale(puff.radius_m, mult)
    puff.max_extent_m = _scale(puff.max_extent_m, mult)

    summary = dict(out.summary)
    for key in ("range_p50_m", "range_p90_m", "range_p95_m", "contamination_radius_m",
                "visual_radius_m"):
        if key in summary:
            summary[key] = float(summary[key]) * mult
    summary["mask_multiplier"] = float(mult)
    summary["mask_spread_multiplier"] = factors["spread_multiplier"]
    summary["mask_leak_fraction"] = factors["leak_fraction"]
    summary["direction_down_deg"] = factors["direction_down_deg"]
    summary["contamination_area_ratio"] = float(mult**2)
    out.summary = summary

    if intervention.mask != "none":
        out.warnings.append(
            "Mask values are scenario multipliers fitted to Pendar & Pascoa, "
            "not measured filtration efficiencies."
        )
        if intervention.mask == "n95":
            out.warnings.append("N95 does NOT mean 95% protection in this model.")
    if intervention.head_bent or abs(intervention.head_angle_deg) > 0:
        out.warnings.append(
            "Head-angle range reduction uses cos(angle) and the Pendar head-bend "
            "area factor; it is a scenario estimate."
        )
    return out
