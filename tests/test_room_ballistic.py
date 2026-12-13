"""Room wiring, Cunningham correction and ballistic droplet tracking.

# SneezeLab - Copyright (c) 2026 Tanaka Zinyengere and Snashco LLC.
# Licensed under the Apache License, Version 2.0 and the SneezeLab Ethical Use Addendum.
"""

from __future__ import annotations

import numpy as np
import pytest

from sneezelab.droplets.ballistic import track_droplets
from sneezelab.models import Environment, SneezeInput
from sneezelab.puff.fallout import cunningham_correction
from sneezelab.simulation.monte_carlo import monte_carlo
from sneezelab.simulation.sneeze import simulate


def test_cunningham_matches_textbook_form() -> None:
    # Cc = 1 + (2*lambda/D) * (1.257 + 0.4*exp(-1.1*D/(2*lambda))), lambda=68 nm.
    assert 1.30 <= float(cunningham_correction(0.5)) <= 1.39
    assert float(cunningham_correction(100.0)) == pytest.approx(1.003, abs=0.01)


def test_ballistic_large_lands_small_stays_airborne() -> None:
    rng = np.random.default_rng(5)
    diameters = np.array([2.0] * 200 + [500.0] * 200)
    out = track_droplets(diameters, np.full(400, 3.0), rng=rng)
    assert out["per_class"]["large"]["fraction_landed"] > 0.8
    assert out["per_class"]["small"]["fraction_landed"] < 0.05
    assert out["landing_p90_m"] is not None and out["landing_p90_m"] > 0.0


def test_simulate_reports_ballistic_footprint() -> None:
    result = simulate(preset="normal_sneeze", seed=42)
    assert result.droplets.ballistic_n_tracked > 0
    assert result.droplets.fraction_landed_large is not None
    assert result.droplets.fraction_landed_large > result.droplets.fraction_landed_small
    assert result.summary["ballistic_fraction_airborne_10s"] == pytest.approx(
        result.droplets.ballistic_fraction_airborne_10s
    )


def test_puff_is_driven_by_implied_volume() -> None:
    result = simulate(preset="normal_sneeze", seed=42)
    assert result.summary["puff_driven_by"] == "implied_velocity_integral"
    assert result.summary["implied_volume_L"] != pytest.approx(
        result.summary["requested_volume_L"], rel=0.05
    )


def test_wind_drift_and_downwind_extent() -> None:
    result = simulate(preset="outdoor_windy_sneeze", seed=42)
    assert result.summary["wind_drift_m_at_10s"] == pytest.approx(30.0, abs=0.5)
    assert result.summary["downwind_extent_p90_m"] > result.summary["range_p90_m"]
    assert len(result.puff.world_centre_m) == len(result.puff.t_s)


def test_ventilation_dilutes_effective_airborne() -> None:
    result = simulate(SneezeInput(seed=3, n_droplets=500, n_samples=50))
    decay = result.summary["ventilation_decay_at_10s"]
    assert 0.0 < decay < 1.0
    assert result.summary["effective_airborne_after_10s"] == pytest.approx(
        result.summary["airborne_after_10s"] * decay
    )
    assert result.summary["effective_airborne_after_10s"] < result.summary["airborne_after_10s"]


def test_small_room_wall_hit() -> None:
    result = simulate(
        SneezeInput(
            seed=1,
            n_droplets=200,
            n_samples=20,
            environment=Environment(room_volume_m3=8.0),
        )
    )
    assert result.summary["room_side_m"] == pytest.approx(2.0)
    assert result.summary["wall_hit"] is True


def test_monte_carlo_room_fields() -> None:
    batch = monte_carlo(preset="outdoor_windy_sneeze", n=150, seed=42)
    assert batch.wind_drift_m_at_10s == pytest.approx(30.0, abs=0.5)
    assert batch.downwind_extent_p90_m > batch.range_p90_m
    assert batch.effective_airborne_after_10s_p50 <= batch.airborne_after_10s_p50
    assert 0.0 < batch.ventilation_decay_at_10s < 1.0
