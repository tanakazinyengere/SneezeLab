"""Unity JSON export (SPEC section 10.3).

# SneezeLab - Copyright (c) 2026 Tanaka Zinyengere and Snashco LLC.
# Licensed under the Apache License, Version 2.0 and the SneezeLab Ethical Use Addendum.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from sneezelab.config import CREDITS, VERSION
from sneezelab.export.common import base_payload, downsample, require_credits
from sneezelab.models import SneezeResult
from sneezelab.parameters.registry import registry


def build_unity_payload(result: SneezeResult) -> dict[str, Any]:
    """Build the Unity-facing JSON document from a simulation result."""
    reg = registry()
    summary = result.summary
    droplets = result.droplets
    puff = result.puff
    peak = float(result.velocity_curve.peak_velocity_ms)
    duration = float(result.velocity_curve.duration_ms)

    pareto = result.input.droplet_distribution == "pareto"
    droplet_count = (
        int(reg.value("ejected_droplet_count")) if pareto else int(droplets.n_droplets)
    )

    payload: dict[str, Any] = base_payload(result)
    payload.update(
        {
            "timing": {
                "duration_ms": duration,
                "peak_time_ms": float(result.velocity_curve.peak_time_ms),
                "peak_velocity_ms": peak,
                "velocity_curve": [
                    {"t_ms": t, "v_ms": v}
                    for t, v in zip(
                        downsample(result.velocity_curve.t_ms, 40),
                        downsample(result.velocity_curve.velocity_ms, 40),
                    )
                ],
            },
            "emission": {
                "cone_vertical_deg": float(result.velocity_curve.spread_vertical_deg),
                "cone_horizontal_deg": float(result.velocity_curve.spread_horizontal_deg),
                "droplet_cone_deg": float(droplets.droplet_cone_deg),
                "droplet_count": droplet_count,
                "droplet_size_median_um": float(droplets.diameter_median_um),
                "droplet_size_p90_um": float(droplets.diameter_p90_um),
            },
            "particles": {
                "small_fraction": float(droplets.fraction_small_lt_5um),
                "mid_fraction": float(droplets.fraction_mid_5_to_100um),
                "large_fraction": float(droplets.fraction_large_gt_100um),
                "small_lifetime_s": 10.0,
                "mid_lifetime_s": 3.0,
                "large_lifetime_s": 0.8,
                "small_speed_ms": float(np_mean(result, default=2.5)),
                "large_speed_ms": min(peak * 0.5, 12.0),
            },
            "puff": {
                "entrainment_alpha": reg.value("entrainment_alpha"),
                "drag_C": reg.value("drag_C"),
                "centre_m": downsample(puff.centre_m, 8),
                "radius_m": downsample(puff.radius_m, 8),
                "max_extent_p50_m": summary.get("range_p50_m"),
                "max_extent_p90_m": summary.get("range_p90_m"),
                "max_extent_p95_m": summary.get("range_p95_m"),
                "max_extent_is_lower_bound": True,
                "downwind_extent_p90_m": summary.get("downwind_extent_p90_m"),
                "wind_offset_m": (
                    puff.wind_offset_m[:: max(1, len(puff.wind_offset_m) // 8)]
                    if puff.wind_offset_m
                    else []
                ),
            },
            "gameplay": {
                "contamination_radius_m": summary.get("range_p50_m"),
                "contamination_radius_p50_m": summary.get("range_p50_m"),
                "contamination_radius_p90_m": summary.get("range_p90_m"),
                "airborne_fraction_after_1s": summary.get("airborne_after_1s"),
                "airborne_fraction_after_10s": summary.get("airborne_after_10s"),
                "effective_airborne_after_10s": summary.get("effective_airborne_after_10s"),
                "ballistic_landing_p50_m": summary.get("ballistic_landing_p50_m"),
                "ballistic_landing_p90_m": summary.get("ballistic_landing_p90_m"),
                "wall_hit": summary.get("wall_hit"),
                "mask_multiplier": summary.get("mask_multiplier", 1.0),
                "humidity_label": summary.get("humidity_label"),
                "sound_radius_m": summary.get("sound_radius_m"),
                "sound_radius_is_game_heuristic": True,
                "bout": summary.get("bout"),
            },
            "audio": {
                "envelope_peak_ms": float(result.velocity_curve.peak_time_ms),
                "envelope_duration_ms": duration,
                "intensity_0_1": min(peak / 23.5, 1.0),
            },
            "engine": {
                "unity": {
                    "units": "meters",
                    "particle_system": "ParticleSystem",
                    "import_note": "Spawn one particle per droplet_count, cone from emission, "
                    "contamination radius from gameplay.contamination_radius_p90_m.",
                }
            },
        }
    )
    if payload["credits"] != CREDITS:
        raise ValueError("Export blocked: credits block was altered.")
    return require_credits(payload)


def np_mean(result: SneezeResult, default: float = 2.5) -> float:
    """Mean droplet speed, falling back to a documented default."""
    value = getattr(result.droplets, "velocity_mean_ms", None)
    return float(value) if value else default


def export_unity(result: SneezeResult, path: str | Path) -> dict[str, Any]:
    """Write the Unity JSON document and return it."""
    payload = build_unity_payload(result)
    out = Path(path)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(
        json.dumps(payload, indent=2, allow_nan=False, ensure_ascii=False), encoding="utf-8"
    )
    return payload


def unity_payload_for(result: SneezeResult) -> dict[str, Any]:
    """Alias kept for readability in tests."""
    return build_unity_payload(result)


__all__ = ["build_unity_payload", "export_unity", "unity_payload_for", "VERSION"]
