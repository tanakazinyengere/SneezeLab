"""Droplet distribution tests.

# SneezeLab - Copyright (c) 2026 Tanaka Zinyengere and Snashco LLC.
# Licensed under the Apache License, Version 2.0 and the SneezeLab Ethical Use Addendum.
"""

from __future__ import annotations

import numpy as np

from sneezelab.droplets.distributions import (
    droplet_class,
    droplet_stats,
    sample_diameters,
    sample_droplet_velocities,
)


def test_han_bimodal_median_matches_han() -> None:
    rng = np.random.default_rng(11)
    d = sample_diameters(50000, "han_bimodal", rng)
    assert 60.0 <= float(np.median(d)) <= 90.0
    assert 40.0 <= float(np.percentile(d, 90)) <= 500.0


def test_unimodal_median_matches_han() -> None:
    rng = np.random.default_rng(12)
    d = sample_diameters(50000, "lognormal_unimodal", rng)
    assert 300.0 <= float(np.median(d)) <= 420.0


def test_all_distributions_are_finite_and_bounded() -> None:
    rng = np.random.default_rng(13)
    for name in (
        "lognormal_unimodal",
        "lognormal_bimodal",
        "gamma_unimodal",
        "han_bimodal",
        "pareto",
    ):
        d = sample_diameters(5000, name, rng)
        assert np.all(np.isfinite(d))
        assert d.min() >= 1.0 and d.max() <= 1000.0


def test_gamma_is_moment_matched_to_unimodal() -> None:
    rng = np.random.default_rng(16)
    gamma = sample_diameters(50000, "gamma_unimodal", rng)
    uni = sample_diameters(50000, "lognormal_unimodal", rng)
    assert abs(float(np.mean(gamma)) - float(np.mean(uni))) / float(np.mean(uni)) < 0.02
    assert 330.0 <= float(np.median(gamma)) <= 400.0
    # Gamma has no long right tail: p99 stays below the log-normal's.
    assert float(np.percentile(gamma, 99)) < float(np.percentile(uni, 99))


def test_velocity_fraction_above_eight_is_low() -> None:
    rng = np.random.default_rng(14)
    v = sample_droplet_velocities(50000, 15.9, rng)
    assert float(np.mean(v > 8.0)) < 0.10
    assert 2.0 <= float(np.mean(v)) <= 5.4


def test_classes_and_stats() -> None:
    assert droplet_class(1.0) == "small"
    assert droplet_class(50.0) == "mid"
    assert droplet_class(500.0) == "large"
    rng = np.random.default_rng(15)
    d = sample_diameters(5000, "han_bimodal", rng)
    v = sample_droplet_velocities(5000, 15.9, rng)
    stats = droplet_stats(d, v)
    total = (
        stats.fraction_small_lt_5um
        + stats.fraction_mid_5_to_100um
        + stats.fraction_large_gt_100um
    )
    assert abs(total - 1.0) < 1e-9
    assert stats.droplet_cone_deg == 100.0
