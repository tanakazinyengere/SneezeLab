"""Full JSON export: every number, plus credits and the disclaimer.

# SneezeLab - Copyright (c) 2026 Tanaka Zinyengere and Snashco LLC.
# Licensed under the Apache License, Version 2.0 and the SneezeLab Ethical Use Addendum.
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any

from sneezelab.config import DISCLAIMER, credits
from sneezelab.models import SneezeResult


def _clean(value: Any) -> Any:
    """Recursively reject NaN / infinity before they reach a game engine."""
    if isinstance(value, float):
        if not math.isfinite(value):
            raise ValueError("Export blocked: non-finite number in result.")
        return value
    if isinstance(value, dict):
        return {str(k): _clean(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_clean(v) for v in value]
    return value


def result_to_dict(result: SneezeResult) -> dict[str, Any]:
    """Serialise a result to a plain dict, credits included."""
    payload = result.model_dump(mode="json")
    payload["credits"] = credits()
    payload["disclaimer"] = DISCLAIMER
    return _clean(payload)


def export_json(result: SneezeResult, path: str | Path) -> dict[str, Any]:
    """Write the full result as JSON and return it."""
    payload = result_to_dict(result)
    out = Path(path)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(
        json.dumps(payload, indent=2, allow_nan=False, ensure_ascii=False), encoding="utf-8"
    )
    return payload
