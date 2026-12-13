"""Godot JSON export: same contract as Unity, GPUParticles3D hints.

# SneezeLab - Copyright (c) 2026 Tanaka Zinyengere and Snashco LLC.
# Licensed under the Apache License, Version 2.0 and the SneezeLab Ethical Use Addendum.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from sneezelab.export.common import require_credits
from sneezelab.export.unity_export import build_unity_payload
from sneezelab.models import SneezeResult


def build_godot_payload(result: SneezeResult) -> dict[str, Any]:
    """Unity contract plus GPUParticles3D import hints."""
    payload = build_unity_payload(result)
    payload["engine"] = {
        "godot": {
            "units": "meters",
            "system": "GPUParticles3D",
            "import_note": "Set amount = emission.droplet_count, lifetime = timing.duration_ms "
            "/ 1000, and drive the cloud with puff.centre_m keyframes.",
            "suggested_process_material": {
                "spread": "emission.droplet_cone_deg",
                "initial_velocity_min": 1.0,
                "initial_velocity_max": "timing.peak_velocity_ms",
                "gravity": [0.0, -9.81, 0.0],
            },
        }
    }
    return require_credits(payload)


def export_godot(result: SneezeResult, path: str | Path) -> dict[str, Any]:
    """Write the Godot JSON document and return it."""
    payload = build_godot_payload(result)
    out = Path(path)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(
        json.dumps(payload, indent=2, allow_nan=False, ensure_ascii=False), encoding="utf-8"
    )
    return payload
