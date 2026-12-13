"""Unreal JSON export: same contract as Unity, Niagara hints, no engine SDK.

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


def build_unreal_payload(result: SneezeResult) -> dict[str, Any]:
    """Unity contract plus Niagara import hints (JSON only in v1)."""
    payload = build_unity_payload(result)
    payload["engine"] = {
        "unreal": {
            "units": "meters",
            "system": "Niagara",
            "import_note": "Use timing.velocity_curve for the emitter envelope and "
            "puff.centre_m for the cloud path. Do not resample below 20 ms near the peak.",
            "suggested_niagara_modules": [
                "Spawn Rate (burst = emission.droplet_count)",
                "Initial Velocity (cone = emission.droplet_cone_deg)",
                "Scale Color (size = emission.droplet_size_median_um)",
            ],
        }
    }
    return require_credits(payload)


def export_unreal(result: SneezeResult, path: str | Path) -> dict[str, Any]:
    """Write the Unreal JSON document and return it."""
    payload = build_unreal_payload(result)
    out = Path(path)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(
        json.dumps(payload, indent=2, allow_nan=False, ensure_ascii=False), encoding="utf-8"
    )
    return payload
