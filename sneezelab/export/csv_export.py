"""CSV export: a flat table of summary and droplet statistics.

# SneezeLab - Copyright (c) 2026 Tanaka Zinyengere and Snashco LLC.
# Licensed under the Apache License, Version 2.0 and the SneezeLab Ethical Use Addendum.
"""

from __future__ import annotations

import csv
from pathlib import Path
from typing import Any

from sneezelab.config import DISCLAIMER, MOTTO, credits
from sneezelab.models import SneezeResult


def rows_for(result: SneezeResult) -> list[tuple[str, str, Any]]:
    """(section, key, value) triples, credits first so they cannot be lost."""
    block = credits()
    rows: list[tuple[str, str, Any]] = [("credits", k, v) for k, v in block.items()]
    rows.append(("disclaimer", "text", DISCLAIMER))
    rows.append(("credits", "motto", MOTTO))
    for key, value in result.summary.items():
        rows.append(("summary", key, value))
    for key, value in result.droplets.model_dump().items():
        rows.append(("droplets", key, value))
    for key, value in result.velocity_curve.model_dump().items():
        if isinstance(value, list):
            continue
        rows.append(("airflow", key, value))
    return rows


def export_csv(result: SneezeResult, path: str | Path) -> list[tuple[str, str, Any]]:
    """Write the CSV and return the rows."""
    rows = rows_for(result)
    out = Path(path)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["section", "key", "value"])
        writer.writerows(rows)
    return rows
