"""Airflow layer tests.

# SneezeLab - Copyright (c) 2026 Tanaka Zinyengere and Snashco LLC.
# Licensed under the Apache License, Version 2.0 and the SneezeLab Ethical Use Addendum.
"""

from __future__ import annotations

import numpy as np

from sneezelab.airflow.geometry import head_direction, mouth_area_m2
from sneezelab.airflow.velocity import (
    curve_checks,
    gamma_velocity_curve,
    implied_volume_L,
    sample_duration,
    sample_peak_time,
    sample_peak_velocity,
    velocity_curve,
)


def test_curve_peaks_at_peak_time() -> None:
    t = np.arange(0, 500, 1.0)
    v = gamma_velocity_curve(t, 15.9, 20.0, 430.0)
    assert int(np.argmax(v)) == 20
    assert abs(float(v.max()) - 15.9) < 1e-9


def test_curve_checks_pass_for_defaults() -> None:
    t, v = velocity_curve(15.9, 20.0, 430.0)
    checks = curve_checks(t, v, 20.0)
    assert checks["peak_within_5_50ms"] is True
    assert checks["non_negative"] is True
    assert checks["starts_near_zero"] is True
    assert checks["ends_near_zero"] is True


def test_implied_volume_is_physiological() -> None:
    t, v = velocity_curve(15.9, 20.0, 430.0)
    volume = implied_volume_L(t, v, mouth_area_m2(0.043))
    assert 0.3 <= volume <= 2.0


def test_samples_stay_in_measured_ranges() -> None:
    rng = np.random.default_rng(1)
    peaks = [sample_peak_velocity(rng) for _ in range(1000)]
    durations = [sample_duration(rng) for _ in range(1000)]
    peak_times = [sample_peak_time(rng) for _ in range(1000)]
    assert all(9.88 <= p <= 23.5 for p in peaks)
    assert all(123.0 <= d <= 828.0 for d in durations)
    assert all(5.0 <= p <= 50.0 for p in peak_times)


def test_geometry() -> None:
    area = mouth_area_m2(0.043)
    assert 5e-4 < area < 1e-3
    assert head_direction(0.0) == [0.0, -0.0, 1.0]
    assert head_direction(90.0)[1] < -0.99
