"""Puff, evaporation, fallout and room tests.

# SneezeLab - Copyright (c) 2026 Tanaka Zinyengere and Snashco LLC.
# Licensed under the Apache License, Version 2.0 and the SneezeLab Ethical Use Addendum.
"""

from __future__ import annotations

import numpy as np

from sneezelab.puff.bourouiba import puff_trajectory
from sneezelab.puff.evaporation import evaporate_diameter, nucleus_diameter_um
from sneezelab.puff.fallout import settling_velocity_ms
from sneezelab.puff.room import (
    apply_room_effects,
    ventilation_decay,
    wall_deposition,
    wind_advection,
)
from sneezelab.models import Environment
from sneezelab.simulation.sneeze import simulate
from sneezelab.validation.fixtures import fixture_input


def test_trajectory_is_monotonic() -> None:
    t = np.linspace(0.0, 2.0, 201)
    centre, radius, extent = puff_trajectory(t, 15.9, 1.0)
    assert np.all(np.diff(centre) > 0)
    assert np.all(np.diff(radius) > 0)
    assert np.allclose(extent, centre + radius)


def test_peak_velocity_extends_reach() -> None:
    t = np.linspace(0.0, 10.0, 101)
    _, _, slow = puff_trajectory(t, 8.0, 1.0)
    _, _, fast = puff_trajectory(t, 22.0, 1.0)
    assert fast[-1] > slow[-1]


def test_evaporation_stops_at_nucleus() -> None:
    nucleus = float(nucleus_diameter_um(100.0))
    early = evaporate_diameter(100.0, np.array([0.0, 0.005, 0.02]), 20.0, 20.0)
    assert early[0] > early[1] > early[2]
    late = evaporate_diameter(100.0, np.array([1.0, 10.0]), 20.0, 20.0)
    assert abs(float(late[0]) - nucleus) < 1e-6
    assert abs(float(late[0]) - float(late[1])) < 1e-6


def test_dry_air_keeps_more_airborne() -> None:
    dry = simulate(fixture_input(seed=5, environment=Environment(
        relative_humidity_pct=20.0, humidity_label="dry")))
    humid = simulate(fixture_input(seed=5, environment=Environment(
        relative_humidity_pct=85.0, humidity_label="humid")))
    assert dry.summary["airborne_after_10s"] > humid.summary["airborne_after_10s"]


def test_settling_velocity_grows_with_size() -> None:
    small = float(settling_velocity_ms(10.0))
    mid = float(settling_velocity_ms(100.0))
    large = float(settling_velocity_ms(1000.0))
    assert small < mid < large


def test_airborne_fraction_is_monotone_decreasing() -> None:
    result = simulate(fixture_input(seed=6))
    airborne = np.asarray(result.puff.airborne_fraction)
    assert np.all(np.diff(airborne) <= 1e-12)


def test_ventilation_and_wind() -> None:
    decay = np.asarray(ventilation_decay(3.0, np.array([0.0, 3600.0])))
    assert decay[0] == 1.0
    assert abs(decay[1] - np.exp(-3.0)) < 1e-9
    offset = wind_advection(2.0, 0.0, np.array([1.0]))
    assert abs(offset[0][2] - 2.0) < 1e-9
    assert wall_deposition(0.05, 0.1) is True
    assert wall_deposition(5.0, 0.1) is False


def test_room_effects_shape() -> None:
    t = np.linspace(0.0, 1.0, 11)
    centre, radius, _ = puff_trajectory(t, 15.9, 1.0)
    effects = apply_room_effects(t, centre, radius, Environment(ventilation_label="normal"),
                                 room_dims_m=(0.5, 4.0, 3.0))
    assert effects["wall_hit"] is True
    assert len(effects["world_centre_m"]) == len(t)
