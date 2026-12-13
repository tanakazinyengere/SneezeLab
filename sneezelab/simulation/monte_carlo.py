"""Monte Carlo batches across the sneeze ensemble (SPEC section 14, milestone 4).

# SneezeLab - Copyright (c) 2026 Tanaka Zinyengere and Snashco LLC.
# Licensed under the Apache License, Version 2.0 and the SneezeLab Ethical Use Addendum.
"""

from __future__ import annotations

import numpy as np

from sneezelab.airflow.velocity import sample_duration, sample_peak_time
from sneezelab.config import DISCLAIMER, MODEL_VERSION, credits
from sneezelab.droplets.distributions import sample_diameters
from sneezelab.models import MonteCarloResult, SneezeInput
from sneezelab.parameters.registry import ParameterRegistry, registry
from sneezelab.puff.bourouiba import puff_trajectory, range_at
from sneezelab.puff.fallout import airborne_at
from sneezelab.scenarios.environments import resolve_environment
from sneezelab.scenarios.masks import intervention_factors
from sneezelab.simulation.results import percentile_summary
from sneezelab.simulation.sneeze import bin_droplets, ensemble_peaks, resolve_input


def monte_carlo(
    input: SneezeInput | None = None,
    n: int | None = None,
    preset: str | None = None,
    seed: int | None = None,
    reg: ParameterRegistry | None = None,
) -> MonteCarloResult:
    """Run ``n`` sneezes and reduce them to percentiles."""
    reg = reg or registry()
    inp, _ = resolve_input(input, preset, seed)
    n_samples = int(n if n is not None else inp.n_samples)
    if n_samples < 2:
        raise ValueError("Monte Carlo needs at least 2 samples.")

    seed_used = (
        int(inp.seed)
        if inp.seed is not None
        else int(np.random.default_rng().integers(0, 2**31 - 1))
    )
    rng = np.random.default_rng(seed_used)
    environment = resolve_environment(inp.environment, reg)
    mult = intervention_factors(inp.intervention, reg)["range_multiplier"]
    t_end = reg.value("simulation_end_time")

    peaks = ensemble_peaks(inp.peak_velocity_ms, n_samples, rng, reg)
    durations = np.array([sample_duration(rng, reg) for _ in range(n_samples)])
    peak_times = np.array([sample_peak_time(rng, reg) for _ in range(n_samples)])

    ranges = range_at(peaks, inp.person.exhaled_volume_L, t_end, reg) * mult
    pcts = percentile_summary(ranges)

    # One representative droplet population for the airborne statistics.
    diameters = sample_diameters(inp.n_droplets, inp.droplet_distribution, rng, reg)
    reps, weights = bin_droplets(diameters)

    air_1s: list[float] = []
    air_10s: list[float] = []
    for peak in peaks:
        _, radius, _ = puff_trajectory(
            np.array([1.0, min(10.0, t_end)]), float(peak), inp.person.exhaled_volume_L, reg=reg
        )
        air_1s.append(
            airborne_at(
                1.0,
                reps,
                weights,
                float(radius[0]) * mult,
                environment.relative_humidity_pct,
                environment.temperature_C,
                reg,
            )
        )
        air_10s.append(
            airborne_at(
                min(10.0, t_end),
                reps,
                weights,
                float(radius[1]) * mult,
                environment.relative_humidity_pct,
                environment.temperature_C,
                reg,
            )
        )

    return MonteCarloResult(
        n_samples=n_samples,
        seed_used=seed_used,
        range_p10_m=pcts["p10"],
        range_p50_m=pcts["p50"],
        range_p90_m=pcts["p90"],
        range_p95_m=pcts["p95"],
        airborne_after_1s_p50=float(np.median(air_1s)),
        airborne_after_10s_p50=float(np.median(air_10s)),
        peak_velocity_p50_ms=float(np.median(peaks)),
        peak_velocity_p90_ms=float(np.percentile(peaks, 90)),
        duration_p50_ms=float(np.median(durations)),
        model_version=MODEL_VERSION,
        credits=credits(),
        disclaimer=DISCLAIMER,
    )
