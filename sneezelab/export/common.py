"""Shared export helpers: downsampling and the credits guard.

# SneezeLab - Copyright (c) 2026 Tanaka Zinyengere and Snashco LLC.
# Licensed under the Apache License, Version 2.0 and the SneezeLab Ethical Use Addendum.
"""

from __future__ import annotations

from typing import Any

from sneezelab.config import DISCLAIMER, MOTTO, VERSION, credits
from sneezelab.models import SneezeResult


def downsample(values: list[float], n: int = 40) -> list[float]:
    """Evenly spaced subset, always including first and last."""
    if len(values) <= n:
        return [float(v) for v in values]
    step = (len(values) - 1) / (n - 1)
    return [float(values[round(i * step)]) for i in range(n)]


def require_credits(payload: dict[str, Any]) -> dict[str, Any]:
    """Refuse to emit a payload without credits, motto and the ethical notice."""
    block = payload.get("credits") or {}
    if block.get("motto") != MOTTO or "ethical_use" not in block:
        raise ValueError("Export blocked: credits block with motto and ethical_use is required.")
    return payload


def base_payload(result: SneezeResult) -> dict[str, Any]:
    """The block every engine export shares."""
    return {
        "credits": credits(),
        "sneezelab_version": VERSION,
        "preset": result.summary.get("preset") or "custom",
        "seed_used": result.seed_used,
        "model_version": result.model_version,
        "disclaimer": DISCLAIMER,
        "parameter_versions": result.parameter_versions,
        "warnings": result.warnings,
    }
