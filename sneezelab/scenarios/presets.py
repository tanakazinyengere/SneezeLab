"""The eight v1 game presets (SPEC section 10.2).

# SneezeLab - Copyright (c) 2026 Tanaka Zinyengere and Snashco LLC.
# Licensed under the Apache License, Version 2.0 and the SneezeLab Ethical Use Addendum.
"""

from __future__ import annotations

from sneezelab.models import (
    Environment,
    Intervention,
    PersonProfile,
    SneezeInput,
)

PRESET_WARNINGS = {
    "violent_allergy_indoor_dry": [
        "Pareto tail distribution and 20% RH: high-spread scenario, treat as an upper-end estimate.",
    ],
    "child_sneeze": [
        "Extrapolated: the underlying PIV ensemble is 10 healthy young adults. "
        "This preset is NOT validated on children.",
    ],
    "outdoor_windy_sneeze": [
        "Outdoor wind advection uses a uniform wind field; real gusts are not modelled.",
    ],
    "double_sneeze_bout": [
        "Bout modelled as two independent puffs 1.2 s apart. Real puffs interact; "
        "this is a documented v1 simplification.",
    ],
    "masked_sneeze": [
        "Mask factors are scenario multipliers fitted to Pendar & Pascoa, "
        "not measured filtration efficiencies.",
    ],
    "suppressed_hand_sneeze": [
        "Hand block is a scenario multiplier, not a measured containment efficiency.",
    ],
}

_PRESETS: dict[str, dict[str, object]] = {
    "gentle_sneeze": {
        "peak_velocity_ms": 8.0,
        "duration_ms": 300.0,
        "droplet_distribution": "lognormal_bimodal",
        "environment": Environment(relative_humidity_pct=45.0),
        "intervention": Intervention(mask="none"),
        "use_case": "NPC background sneeze",
    },
    "normal_sneeze": {
        "peak_velocity_ms": 15.9,
        "duration_ms": 430.0,
        "droplet_distribution": "han_bimodal",
        "environment": Environment(relative_humidity_pct=45.0),
        "intervention": Intervention(mask="none"),
        "use_case": "Default sneeze",
    },
    "violent_allergy_indoor_dry": {
        "peak_velocity_ms": 22.0,
        "duration_ms": 500.0,
        "droplet_distribution": "pareto",
        "environment": Environment(
            relative_humidity_pct=20.0,
            ventilation_label="poor",
            humidity_label="dry",
        ),
        "intervention": Intervention(mask="none"),
        "use_case": "Survival / plague game, high spread",
    },
    "suppressed_hand_sneeze": {
        "peak_velocity_ms": 10.0,
        "duration_ms": 350.0,
        "droplet_distribution": "lognormal_bimodal",
        "environment": Environment(relative_humidity_pct=45.0),
        "intervention": Intervention(mask="hand"),
        "use_case": "Stealth, close-quarters",
    },
    "masked_sneeze": {
        "peak_velocity_ms": 12.0,
        "duration_ms": 430.0,
        "droplet_distribution": "han_bimodal",
        "environment": Environment(relative_humidity_pct=45.0),
        "intervention": Intervention(mask="surgical"),
        "use_case": "Hospital / pandemic sim",
    },
    "outdoor_windy_sneeze": {
        "peak_velocity_ms": 16.0,
        "duration_ms": 430.0,
        "droplet_distribution": "pareto",
        "environment": Environment(
            relative_humidity_pct=45.0,
            wind_speed_ms=3.0,
            wind_direction_deg=0.0,
            ventilation_label="outdoor",
        ),
        "intervention": Intervention(mask="none"),
        "use_case": "Open world",
    },
    "child_sneeze": {
        "peak_velocity_ms": 7.0,
        "duration_ms": 300.0,
        "droplet_distribution": "lognormal_unimodal",
        "environment": Environment(relative_humidity_pct=45.0),
        "intervention": Intervention(mask="none"),
        "person": PersonProfile(age_years=8.0, notes="Extrapolated, not validated on children"),
        "use_case": "Child NPC - LABEL as extrapolated",
    },
    "double_sneeze_bout": {
        "peak_velocity_ms": 15.9,
        "duration_ms": 430.0,
        "droplet_distribution": "han_bimodal",
        "environment": Environment(relative_humidity_pct=45.0),
        "intervention": Intervention(mask="none"),
        "bout": {"n_sneezes": 2, "gap_s": 1.2},
        "use_case": "Comedy / animation",
    },
}

PRESET_IDS = tuple(_PRESETS)


def preset_names() -> list[str]:
    """All preset ids, stable order."""
    return list(PRESET_IDS)


def list_presets() -> dict[str, dict[str, object]]:
    """Preset table for the CLI and docs."""
    return {name: dict(body) for name, body in _PRESETS.items()}


def get_preset(name: str) -> SneezeInput:
    """Build a :class:`SneezeInput` for a preset id."""
    if name not in _PRESETS:
        raise KeyError(f"Unknown preset '{name}'. Known: {', '.join(PRESET_IDS)}")
    body = _PRESETS[name]
    payload = {k: v for k, v in body.items() if k not in ("use_case", "bout")}
    return SneezeInput(**payload)


def preset_warnings(name: str) -> list[str]:
    """Scenario caveats that must travel with a preset result."""
    return list(PRESET_WARNINGS.get(name, []))


def preset_bout(name: str) -> dict[str, float] | None:
    """Bout metadata for presets that model more than one sneeze."""
    body = _PRESETS.get(name, {})
    bout = body.get("bout")
    return dict(bout) if isinstance(bout, dict) else None
