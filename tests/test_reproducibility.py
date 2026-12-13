"""Reproducibility tests: seeds, Monte Carlo stability, JSON round-trip.

# SneezeLab - Copyright (c) 2026 Tanaka Zinyengere and Snashco LLC.
# Licensed under the Apache License, Version 2.0 and the SneezeLab Ethical Use Addendum.
"""

from __future__ import annotations

import json

from sneezelab.models import SneezeInput
from sneezelab.simulation.monte_carlo import monte_carlo
from sneezelab.simulation.sneeze import simulate
from sneezelab.validation.fixtures import fixture_input


def test_same_seed_identical_output() -> None:
    a = simulate(fixture_input(seed=42))
    b = simulate(fixture_input(seed=42))
    assert a.model_dump() == b.model_dump()


def test_different_seed_changes_droplets() -> None:
    a = simulate(fixture_input(seed=42))
    b = simulate(fixture_input(seed=43))
    assert a.droplets.diameter_median_um != b.droplets.diameter_median_um


def test_seed_is_recorded() -> None:
    result = simulate(SneezeInput(seed=None, n_droplets=500, n_samples=50))
    assert isinstance(result.seed_used, int)
    assert simulate(SneezeInput(seed=result.seed_used, n_droplets=500, n_samples=50)).seed_used == (
        result.seed_used
    )


def test_monte_carlo_is_stable_with_seed() -> None:
    first = monte_carlo(fixture_input(seed=7), n=200)
    second = monte_carlo(fixture_input(seed=7), n=200)
    assert first.model_dump() == second.model_dump()
    assert first.range_p50_m <= first.range_p90_m <= first.range_p95_m


def test_result_round_trips_through_json() -> None:
    result = simulate(fixture_input(seed=5))
    text = json.dumps(result.model_dump(mode="json"), allow_nan=False)
    assert len(text) > 1000
    assert json.loads(text)["seed_used"] == result.seed_used


def test_result_contains_credits_and_versions() -> None:
    result = simulate(fixture_input(seed=6))
    assert result.credits["copyright_holder"] == "Tanaka Zinyengere and Snashco LLC"
    assert result.parameter_versions
    assert result.model_version
