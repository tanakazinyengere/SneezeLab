"""Parameter registry: the single source of truth for every physics constant.

No module outside this package may hardcode a physical constant.

# SneezeLab - Copyright (c) 2026 Tanaka Zinyengere and Snashco LLC.
# Licensed under the Apache License, Version 2.0 and the SneezeLab Ethical Use Addendum.
"""

from __future__ import annotations

import math
from functools import lru_cache
from pathlib import Path
from typing import Any

import yaml
from pydantic import BaseModel, ConfigDict, Field

from sneezelab.config import PARAMS_DIR

GROUP_FILES = {
    "airflow": "airflow.yaml",
    "droplets": "droplets.yaml",
    "puff": "puff.yaml",
    "reflex": "reflex.yaml",
    "baseline": "baseline.yaml",
    "interventions": "interventions.yaml",
}


class ParameterEntry(BaseModel):
    """One parameter and its provenance (SPEC 4.3)."""

    model_config = ConfigDict(extra="allow")

    value: float
    unit: str
    distribution: str | None = None
    distribution_params: dict[str, float] = Field(default_factory=dict)
    range_min: float | None = None
    range_max: float | None = None
    valid_range: list[float] | None = None
    warning_outside_valid: str | None = None
    warning: str | None = None
    population: str | None = None
    n: int | None = None
    method: str | None = None
    source: str
    source_url: str
    version: str = "1.0"
    last_reviewed: str = "2026-12-12"

    def dist_params_invalid(self) -> bool:
        """True when a distribution parameter is non-finite or a bad scale."""
        for key, val in self.distribution_params.items():
            if not math.isfinite(val) or ("sd" in key and val <= 0):
                return True
        return False


class ParameterError(KeyError):
    """Raised for an unknown parameter name."""


class ParameterRegistry:
    """Load, get, list and validate parameter YAML files."""

    def __init__(self, params_dir: Path | None = None) -> None:
        self.params_dir = Path(params_dir or PARAMS_DIR)
        self._entries: dict[str, ParameterEntry] = {}
        self._groups: dict[str, str] = {}
        self._load()

    def _load(self) -> None:
        for group, filename in GROUP_FILES.items():
            path = self.params_dir / filename
            if not path.exists():
                raise FileNotFoundError(f"Missing parameter file: {path}")
            raw: dict[str, Any] = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
            for name, body in (raw.get("parameters") or {}).items():
                if name in self._entries:
                    raise ValueError(f"Duplicate parameter '{name}' in {filename}")
                self._entries[name] = ParameterEntry.model_validate(body)
                self._groups[name] = group

    # -- access ---------------------------------------------------------
    def get(self, name: str) -> ParameterEntry:
        try:
            return self._entries[name]
        except KeyError as exc:
            raise ParameterError(
                f"Unknown parameter '{name}'. Known: {', '.join(sorted(self._entries))}"
            ) from exc

    def value(self, name: str) -> float:
        return self.get(name).value

    def params(self, name: str) -> dict[str, float]:
        return dict(self.get(name).distribution_params)

    def group_of(self, name: str) -> str:
        return self._groups[name]

    def names(self) -> list[str]:
        return sorted(self._entries)

    def by_group(self, group: str) -> dict[str, ParameterEntry]:
        return {n: e for n, e in self._entries.items() if self._groups[n] == group}

    def versions(self) -> dict[str, str]:
        """Parameter-set versions, embedded in every result."""
        groups: dict[str, str] = {}
        for name, entry in self._entries.items():
            group = self._groups[name]
            groups.setdefault(group, entry.version)
            if entry.version != groups[group]:
                groups[f"{group}:{name}"] = entry.version
        return groups

    def trigger_probability(self, trigger_type: str) -> float:
        return self.value(f"trigger_{trigger_type}")

    # -- validation -----------------------------------------------------
    def validate(self) -> list[str]:
        """Return a list of human-readable problems; empty means clean."""
        problems: list[str] = []
        for name, entry in self._entries.items():
            if not entry.source or not entry.source_url:
                problems.append(f"{name}: missing source or source_url")
            if entry.valid_range and entry.range_min is not None:
                if entry.range_min < entry.valid_range[0]:
                    problems.append(f"{name}: range_min outside valid_range")
            if entry.dist_params_invalid():
                problems.append(f"{name}: distribution params non-finite or non-positive")
        return problems


@lru_cache(maxsize=1)
def registry() -> ParameterRegistry:
    """Process-wide cached registry."""
    return ParameterRegistry()
