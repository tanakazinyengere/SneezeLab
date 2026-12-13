"""Monte Carlo ensemble tests: joint sampling, mask bands, sensitivity ranking.

# SneezeLab - Copyright (c) 2026 Tanaka Zinyengere and Snashco LLC.
# Licensed under the Apache License, Version 2.0 and the SneezeLab Ethical Use Addendum.
"""

from __future__ import annotations

from sneezelab.models import Intervention
from sneezelab.simulation.monte_carlo import monte_carlo
from sneezelab.validation.fixtures import fixture_input


def test_joint_ensemble_carries_volume_band_and_sensitivity() -> None:
    batch = monte_carlo(fixture_input(seed=3), n=150)
    assert batch.ensemble == "joint"
    assert batch.implied_volume_p10_L < batch.implied_volume_p50_L < batch.implied_volume_p90_L
    assert batch.range_p10_m <= batch.range_p50_m <= batch.range_p90_m <= batch.range_p95_m
    assert set(batch.sensitivity) == {"range_p90_m", "airborne_after_10s"}
    assert "peak_velocity_ms" in batch.sensitivity["range_p90_m"]


def test_fixed_ensemble_pins_the_requested_volume() -> None:
    batch = monte_carlo(fixture_input(seed=3), n=150, joint=False)
    assert batch.ensemble == "fixed"
    requested = fixture_input(seed=3).person.exhaled_volume_L
    assert batch.implied_volume_p50_L == requested
    assert batch.implied_volume_p10_L == batch.implied_volume_p90_L


def test_mask_reports_baseline_and_fit_band() -> None:
    batch = monte_carlo(
        fixture_input(seed=4, intervention=Intervention(mask="cloth")), n=150
    )
    assert batch.baseline_range_p90_m > batch.range_p90_m
    assert 0.0 < batch.range_reduction_ratio_p90 < 1.0
    assert batch.mask_multiplier_p10 < batch.mask_multiplier_p90
    assert any("mask-fit variability" in warning for warning in batch.warnings)


def test_no_mask_leaves_fit_band_flat() -> None:
    batch = monte_carlo(fixture_input(seed=4), n=150)
    assert batch.mask_multiplier_p10 == batch.mask_multiplier_p90 == 1.0
    assert batch.range_reduction_ratio_p90 == 1.0


def test_masked_sensitivity_is_ranked_by_absolute_influence() -> None:
    batch = monte_carlo(
        fixture_input(seed=5, intervention=Intervention(mask="surgical")), n=150
    )
    values = list(batch.sensitivity["range_p90_m"].values())
    assert values == sorted(values, key=abs, reverse=True)
    assert batch.sensitivity["range_p90_m"]["mask_multiplier"] > 0.5


def test_batch_is_reproducible_and_serialisable() -> None:
    first = monte_carlo(fixture_input(seed=6), n=150)
    second = monte_carlo(fixture_input(seed=6), n=150)
    assert first.model_dump() == second.model_dump()
    assert '"sensitivity"' in first.model_dump_json()
