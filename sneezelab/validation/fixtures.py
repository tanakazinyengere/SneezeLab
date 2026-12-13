"""Small deterministic fixtures shared by the checks and the tests.

# SneezeLab - Copyright (c) 2026 Tanaka Zinyengere and Snashco LLC.
# Licensed under the Apache License, Version 2.0 and the SneezeLab Ethical Use Addendum.
"""

from __future__ import annotations

from sneezelab.models import Environment, SneezeInput
from sneezelab.simulation.sneeze import simulate


def fixture_input(seed: int = 2026, **overrides: object) -> SneezeInput:
    """A small, fast, deterministic input for tests."""
    payload: dict[str, object] = {
        "seed": seed,
        "n_droplets": 3000,
        "n_samples": 200,
    }
    payload.update(overrides)
    return SneezeInput(**payload)  # type: ignore[arg-type]


def fixture_result(seed: int = 2026, **overrides: object):  # type: ignore[no-untyped-def]
    """A fast deterministic SneezeResult."""
    return simulate(fixture_input(seed, **overrides))


def dry_environment() -> Environment:
    return Environment(relative_humidity_pct=20.0, humidity_label="dry", ventilation_label="poor")


def humid_environment() -> Environment:
    return Environment(relative_humidity_pct=85.0, humidity_label="humid")
