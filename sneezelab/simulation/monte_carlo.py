"""Monte Carlo batches across the full sneeze ensemble (SPEC section 14, milestone 4).

Each realisation is one coherent sneeze, not one variable around a pinned point: the
peak velocity, duration and peak time are drawn, the velocity curve is integrated to an
implied exhaled volume, and that volume drives the puff. With a mask on, the scenario
multiplier itself is sampled so the reported range carries a fit band.

# SneezeLab - Copyright (c) 2026 Tanaka Zinyengere and Snashco LLC.
# Licensed under the Apache License, Version 2.0 and the SneezeLab Ethical Use Addendum.
"""

from __future__ import annotations

import math

import numpy as np

from sneezelab.airflow.geometry import mouth_area_m2
from sneezelab.airflow.velocity import (
    implied_volume_L,
    sample_duration,
    sample_peak_time,
    velocity_curve,
)
from sneezelab.config import DISCLAIMER, MODEL_VERSION, credits
from sneezelab.droplets.distributions import sample_diameters
from sneezelab.models import MonteCarloResult, SneezeInput
from sneezelab.parameters.registry import ParameterRegistry, registry
from sneezelab.puff.bourouiba import puff_geometry_at
from sneezelab.puff.fallout import airborne_at
from sneezelab.scenarios.environments import resolve_environment
from sneezelab.scenarios.masks import intervention_factors
from sneezelab.simulation.results import percentile_summary
from sneezelab.simulation.sneeze import bin_droplets, ensemble_peaks, resolve_input


def _rank(values: np.ndarray) -> np.ndarray:
    """Average-free ordinal rank (ties get distinct ranks; adequate for large samples)."""
    return np.argsort(np.argsort(np.asarray(values, dtype=float), kind="stable")).astype(float)


def rank_correlations(
    drivers: dict[str, np.ndarray], target: np.ndarray
) -> dict[str, float]:
    """Spearman rank correlations, strongest first; constant drivers are dropped."""
    ranked_target = _rank(target)
    out: dict[str, float] = {}
    for name, values in drivers.items():
        arr = np.asarray(values, dtype=float)
        if arr.size < 3 or float(np.std(arr)) == 0.0:
            continue
        rho = float(np.corrcoef(_rank(arr), ranked_target)[0, 1])
        if np.isfinite(rho):
            out[name] = rho
    return dict(sorted(out.items(), key=lambda item: abs(item[1]), reverse=True))


def monte_carlo(
    input: SneezeInput | None = None,
    n: int | None = None,
    preset: str | None = None,
    seed: int | None = None,
    reg: ParameterRegistry | None = None,
    joint: bool = True,
) -> MonteCarloResult:
    """Run ``n`` sneezes and reduce them to percentiles.

    ``joint=True`` (default) resamples the whole airflow curve per sneeze and integrates
    it to an implied volume. ``joint=False`` reproduces the original behaviour: only peak
    velocity varies around the pinned scenario, at the requested exhaled volume.
    """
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
    base_mult = intervention_factors(inp.intervention, reg)["range_multiplier"]
    t_end = float(reg.value("simulation_end_time"))

    # -- Airflow ensemble: one coherent curve per realisation -----------------
    peaks = ensemble_peaks(inp.peak_velocity_ms, n_samples, rng, reg)
    durations = np.array([sample_duration(rng, reg) for _ in range(n_samples)])
    peak_times = np.array([sample_peak_time(rng, reg) for _ in range(n_samples)])

    if joint:
        area = mouth_area_m2(inp.person.mouth_width_m, reg=reg)
        volumes = np.array(
            [
                implied_volume_L(*velocity_curve(peak, tp, dur, reg=reg), area)
                for peak, tp, dur in zip(peaks, peak_times, durations)
            ]
        )
    else:
        volumes = np.full(n_samples, float(inp.person.exhaled_volume_L))

    # -- Mask fit band --------------------------------------------------------
    if joint and inp.intervention.mask != "none":
        sigma = float(reg.value("mask_fit_sigma"))
        masks = base_mult * np.exp(rng.normal(0.0, sigma, n_samples))
    else:
        masks = np.full(n_samples, base_mult)

    # -- Puff extent at the end of the window, with and without the mask ------
    _, radius_10s, extent = puff_geometry_at(peaks, volumes, t_end, reg)
    _, radius_1s, _ = puff_geometry_at(peaks, volumes, 1.0, reg)
    ranges = extent * masks
    pcts = percentile_summary(ranges)
    baseline_pcts = percentile_summary(extent)

    # -- Airborne fraction, one representative droplet population -------------
    diameters = sample_diameters(inp.n_droplets, inp.droplet_distribution, rng, reg)
    reps, weights = bin_droplets(diameters)
    air_1s = np.array(
        [
            airborne_at(
                1.0,
                reps,
                weights,
                float(radius) * float(fit),
                environment.relative_humidity_pct,
                environment.temperature_C,
                reg,
            )
            for radius, fit in zip(radius_1s, masks)
        ]
    )
    air_10s = np.array(
        [
            airborne_at(
                min(10.0, t_end),
                reps,
                weights,
                float(radius) * float(fit),
                environment.relative_humidity_pct,
                environment.temperature_C,
                reg,
            )
            for radius, fit in zip(radius_10s, masks)
        ]
    )

    drivers = {
        "peak_velocity_ms": peaks,
        "duration_ms": durations,
        "implied_volume_L": volumes,
        "mask_multiplier": masks,
    }
    sensitivity = {
        "range_p90_m": rank_correlations(drivers, ranges),
        "airborne_after_10s": rank_correlations(drivers, air_10s),
    }

    warnings: list[str] = []
    if joint and inp.intervention.mask != "none":
        warnings.append(
            "Masked range percentiles include lognormal mask-fit variability "
            f"(sigma {reg.value('mask_fit_sigma')}); the fit spread is a SneezeLab "
            "assumption, and mask factors remain scenario multipliers."
        )
    warnings.append(
        "Sensitivity values are Spearman rank correlations. The drivers are correlated "
        "(exhaled volume is implied by peak, peak time and duration), so this ranks "
        "influence rather than decomposing variance."
    )

    volume_pcts = percentile_summary(volumes)
    mask_pcts = percentile_summary(masks)

    # Room scenario fields: ventilation dilution multiplies the airborne
    # fractions; forward wind drift adds to the still-air puff extent.
    ach = float(environment.air_changes_per_hour or 0.0)
    decay_1s = float(np.exp(-ach * 1.0 / 3600.0))
    decay_10s = float(np.exp(-ach * min(10.0, t_end) / 3600.0))
    drift_10s = float(environment.wind_speed_ms) * min(10.0, t_end)
    forward_10s = drift_10s * math.cos(
        math.radians(float(environment.wind_direction_deg))
    )

    return MonteCarloResult(
        n_samples=n_samples,
        seed_used=seed_used,
        ensemble="joint" if joint else "fixed",
        range_p10_m=pcts["p10"],
        range_p50_m=pcts["p50"],
        range_p90_m=pcts["p90"],
        range_p95_m=pcts["p95"],
        baseline_range_p50_m=baseline_pcts["p50"],
        baseline_range_p90_m=baseline_pcts["p90"],
        range_reduction_ratio_p90=float(pcts["p90"] / max(baseline_pcts["p90"], 1e-12)),
        airborne_after_1s_p50=float(np.median(air_1s)),
        airborne_after_1s_p10=float(np.percentile(air_1s, 10)),
        airborne_after_1s_p90=float(np.percentile(air_1s, 90)),
        airborne_after_10s_p50=float(np.median(air_10s)),
        airborne_after_10s_p10=float(np.percentile(air_10s, 10)),
        airborne_after_10s_p90=float(np.percentile(air_10s, 90)),
        peak_velocity_p50_ms=float(np.median(peaks)),
        peak_velocity_p90_ms=float(np.percentile(peaks, 90)),
        duration_p50_ms=float(np.median(durations)),
        implied_volume_p10_L=volume_pcts["p10"],
        implied_volume_p50_L=volume_pcts["p50"],
        implied_volume_p90_L=volume_pcts["p90"],
        mask_multiplier_p10=mask_pcts["p10"],
        mask_multiplier_p90=mask_pcts["p90"],
        sensitivity=sensitivity,
        warnings=warnings,
        effective_airborne_after_1s_p50=float(np.median(air_1s) * decay_1s),
        effective_airborne_after_10s_p50=float(np.median(air_10s) * decay_10s),
        ventilation_decay_at_10s=decay_10s,
        wind_drift_m_at_10s=drift_10s,
        downwind_extent_p90_m=float(pcts["p90"]) + forward_10s,
        model_version=MODEL_VERSION,
        credits=credits(),
        disclaimer=DISCLAIMER,
    )
