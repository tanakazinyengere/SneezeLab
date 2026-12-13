"""One sneeze, end to end: trigger to puff (SPEC section 3).

    TRIGGER -> AIRFLOW -> DROPLETS -> PUFF / CLOUD -> EVAPORATION + FALLOUT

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
    sample_peak_velocity,
    sample_spread_angles,
    velocity_curve,
)
from sneezelab.config import DISCLAIMER, MODEL_VERSION, credits
from sneezelab.droplets.ballistic import track_droplets
from sneezelab.droplets.distributions import (
    droplet_stats,
    sample_diameters,
    sample_droplet_velocities,
)
from sneezelab.models import (
    PuffTrajectory,
    SneezeInput,
    SneezeResult,
    VelocityCurve,
)
from sneezelab.parameters.registry import ParameterRegistry, registry
from sneezelab.puff.bourouiba import puff_trajectory, range_at
from sneezelab.puff.fallout import airborne_fractions
from sneezelab.puff.room import apply_room_effects
from sneezelab.scenarios.environments import resolve_environment, room_box_from_volume
from sneezelab.scenarios.masks import apply_intervention, intervention_factors
from sneezelab.scenarios.presets import get_preset, preset_bout, preset_warnings
from sneezelab.simulation.results import (
    build_warnings,
    environment_label,
    percentile_summary,
    sound_radius_m,
)


def resolve_input(
    input: SneezeInput | None = None,
    preset: str | None = None,
    seed: int | None = None,
) -> tuple[SneezeInput, str | None]:
    """Resolve a preset name and/or explicit input into one validated input."""
    if preset is not None and input is not None:
        raise ValueError("Pass either 'preset' or 'input', not both.")
    if preset is not None:
        resolved = get_preset(preset)
    elif input is not None:
        resolved = input
    else:
        resolved = SneezeInput()
    if seed is not None:
        resolved = resolved.model_copy(update={"seed": seed})
    return resolved, preset


def ensemble_peaks(
    base_peak: float | None,
    n: int,
    rng: np.random.Generator,
    reg: ParameterRegistry | None = None,
) -> np.ndarray:
    """Peak-velocity ensemble.

    With no fixed peak this is the measured PIV ensemble. With a fixed peak (a preset
    or explicit input) the spread is the same relative uncertainty (sd 2.8 m/s at the
    15.9 m/s reference), so range percentiles stay meaningful for a pinned scenario.
    """
    reg = reg or registry()
    p = reg.params("peak_velocity")
    if base_peak is None:
        return np.array([sample_peak_velocity(rng, reg) for _ in range(n)])
    sd = p["sd"] * float(np.clip(base_peak / 15.9, 0.4, 1.6))
    peaks = rng.normal(base_peak, sd, n)
    return np.clip(peaks, max(p["low"], 0.2 * base_peak), min(p["high"], 1.8 * base_peak))


def bin_droplets(
    diameters_um: np.ndarray, n_bins: int = 60
) -> tuple[np.ndarray, np.ndarray]:
    """Log-binned representative diameters and weights for the fallout integral."""
    d = np.asarray(diameters_um, dtype=float)
    lo = max(float(np.min(d)), 1e-3)
    hi = max(float(np.max(d)), lo * 1.01)
    edges = np.geomspace(lo, hi, n_bins + 1)
    counts, _ = np.histogram(d, bins=edges)
    reps = np.sqrt(edges[:-1] * edges[1:])
    weights = counts / max(counts.sum(), 1)
    keep = weights > 0
    return reps[keep], weights[keep]


def simulate(
    input: SneezeInput | None = None,
    preset: str | None = None,
    seed: int | None = None,
    reg: ParameterRegistry | None = None,
) -> SneezeResult:
    """Run one complete sneeze and return a reproducible :class:`SneezeResult`."""
    reg = reg or registry()
    inp, preset_name = resolve_input(input, preset, seed)
    seed_used = (
        int(inp.seed)
        if inp.seed is not None
        else int(np.random.default_rng().integers(0, 2**31 - 1))
    )
    rng = np.random.default_rng(seed_used)

    # -- Layer 2: airflow -------------------------------------------------
    peak = float(inp.peak_velocity_ms) if inp.peak_velocity_ms is not None else (
        sample_peak_velocity(rng, reg)
    )
    duration = float(inp.duration_ms) if inp.duration_ms is not None else sample_duration(rng, reg)
    peak_time = sample_peak_time(rng, reg)
    v_angle, h_angle = sample_spread_angles(rng, reg)

    t_ms, v_ms = velocity_curve(peak, peak_time, duration, reg=reg)
    area = mouth_area_m2(inp.person.mouth_width_m, reg=reg)
    volume_L = implied_volume_L(t_ms, v_ms, area)

    # -- Layer 3: droplets ------------------------------------------------
    diameters = sample_diameters(inp.n_droplets, inp.droplet_distribution, rng, reg)
    velocities = sample_droplet_velocities(inp.n_droplets, peak, rng, reg)
    stats = droplet_stats(diameters, velocities, reg)
    environment = resolve_environment(inp.environment, reg)
    t_end = float(reg.value("simulation_end_time"))
    ball = track_droplets(
        diameters, velocities, rng=rng, environment=environment, reg=reg, t_end_s=t_end
    )
    stats.ballistic_n_tracked = int(ball["n_tracked"])
    stats.ballistic_landing_p50_m = ball["landing_p50_m"]
    stats.ballistic_landing_p90_m = ball["landing_p90_m"]
    stats.ballistic_fraction_airborne_10s = float(ball["fraction_airborne_at_end"])
    per_class = ball["per_class"]
    stats.landing_median_small_m = per_class["small"]["landing_median_m"]
    stats.landing_median_mid_m = per_class["mid"]["landing_median_m"]
    stats.landing_median_large_m = per_class["large"]["landing_median_m"]
    stats.fraction_landed_small = per_class["small"]["fraction_landed"]
    stats.fraction_landed_mid = per_class["mid"]["fraction_landed"]
    stats.fraction_landed_large = per_class["large"]["fraction_landed"]

    # -- Layer 4: puff ----------------------------------------------------
    # The puff is driven by the volume implied by the velocity curve (the same
    # joint convention as Monte Carlo), not the separately requested volume.
    n_steps = int(reg.value("simulation_samples"))
    t_puff = np.linspace(0.0, t_end, n_steps)
    centre, radius, extent = puff_trajectory(t_puff, peak, volume_L, reg=reg)

    factors = intervention_factors(inp.intervention, reg)
    mult = factors["range_multiplier"]
    reps, weights = bin_droplets(diameters)
    airborne, deposited = airborne_fractions(
        t_puff,
        reps,
        weights,
        radius * mult,
        environment.relative_humidity_pct,
        environment.temperature_C,
        reg,
    )

    # -- Range percentiles across the ensemble ----------------------------
    peaks = ensemble_peaks(peak, inp.n_samples, rng, reg)
    ranges = range_at(peaks, volume_L, t_end, reg)
    pcts = percentile_summary(ranges)

    idx_1s = int(np.argmin(np.abs(t_puff - 1.0)))
    idx_10s = int(np.argmin(np.abs(t_puff - 10.0)))

    summary: dict[str, object] = {
        "preset": preset_name,
        "range_p50_m": pcts["p50"],
        "range_p90_m": pcts["p90"],
        "range_p95_m": pcts["p95"],
        "range_p10_m": pcts["p10"],
        "contamination_radius_m": pcts["p90"],
        "visual_radius_m": pcts["p50"],
        "max_extent_is_lower_bound": True,
        "airborne_after_1s": float(airborne[idx_1s]),
        "airborne_after_10s": float(airborne[idx_10s]),
        "deposited_after_10s": float(deposited[idx_10s]),
        "peak_velocity_ms": peak,
        "duration_ms": duration,
        "peak_time_ms": peak_time,
        "implied_volume_L": volume_L,
        "requested_volume_L": inp.person.exhaled_volume_L,
        "puff_driven_by": "implied_velocity_integral",
        "ballistic_landing_p50_m": stats.ballistic_landing_p50_m,
        "ballistic_landing_p90_m": stats.ballistic_landing_p90_m,
        "ballistic_fraction_airborne_10s": stats.ballistic_fraction_airborne_10s,
        "landing_median_small_m": stats.landing_median_small_m,
        "landing_median_mid_m": stats.landing_median_mid_m,
        "landing_median_large_m": stats.landing_median_large_m,
        "fraction_landed_small": stats.fraction_landed_small,
        "fraction_landed_mid": stats.fraction_landed_mid,
        "fraction_landed_large": stats.fraction_landed_large,
        "spread_vertical_deg": v_angle,
        "spread_horizontal_deg": h_angle,
        "droplet_cone_deg": stats.droplet_cone_deg,
        "droplet_count": inp.n_droplets,
        "mask_multiplier": float(mult),
        "head_bent": bool(inp.intervention.head_bent),
        "head_angle_deg": float(inp.intervention.head_angle_deg),
        "humidity_label": environment_label(environment, reg),
        "relative_humidity_pct": environment.relative_humidity_pct,
        "temperature_C": environment.temperature_C,
        "air_changes_per_hour": environment.air_changes_per_hour,
        "ventilation_label": environment.ventilation_label,
        "wind_speed_ms": environment.wind_speed_ms,
        "sound_radius_m": sound_radius_m(peak, reg),
        "sound_radius_is_game_heuristic": True,
        "n_samples": inp.n_samples,
        "bout": preset_bout(preset_name) if preset_name else None,
    }

    extra_warnings = preset_warnings(preset_name) if preset_name else []
    warnings = build_warnings(
        inp, peak, duration, volume_L, environment, extra=extra_warnings, reg=reg
    )
    requested_L = float(inp.person.exhaled_volume_L)
    if requested_L > 0 and abs(volume_L - requested_L) / requested_L > 0.5:
        warnings.append(
            f"Implied volume {volume_L:.2f} L differs from requested {requested_L:.2f} L "
            "by >50%; the puff follows the velocity-curve integral (joint convention)."
        )
    warnings.append(
        "Ballistic landing distances track individual droplets (Stokes drag, "
        "evaporation, wind); they are a deposition footprint, distinct from the "
        "puff-cloud extent, and no landed droplet is removed from the cloud model."
    )

    result = SneezeResult(
        input=inp,
        velocity_curve=VelocityCurve(
            t_ms=[float(x) for x in t_ms],
            velocity_ms=[float(x) for x in v_ms],
            peak_velocity_ms=peak,
            peak_time_ms=peak_time,
            duration_ms=duration,
            implied_volume_L=volume_L,
            spread_vertical_deg=v_angle,
            spread_horizontal_deg=h_angle,
        ),
        droplets=stats,
        puff=PuffTrajectory(
            t_s=[float(x) for x in t_puff],
            centre_m=[float(x) for x in centre],
            radius_m=[float(x) for x in radius],
            max_extent_m=[float(x) for x in extent],
            airborne_fraction=[float(x) for x in airborne],
            deposited_fraction=[float(x) for x in deposited],
        ),
        summary=summary,
        warnings=warnings,
        parameter_versions=reg.versions(),
        seed_used=seed_used,
        model_version=MODEL_VERSION,
        credits=credits(),
        disclaimer=DISCLAIMER,
    )

    if _has_intervention(inp):
        result = apply_intervention(result, inp.intervention, reg)
    return _apply_room(result, inp, reg)


def _apply_room(result: SneezeResult, inp: SneezeInput, reg: ParameterRegistry) -> SneezeResult:
    """Attach ventilation decay, wind drift and wall contact to a finished result.

    Runs after any intervention scaling, so the room fields describe the final
    puff. ``effective_airborne_*`` multiplies the cloud airborne fraction by the
    ventilation dilution factor only; droplets removed by dilution are a room
    effect, not a settling deposition, and are reported separately.
    """
    environment = resolve_environment(inp.environment, reg)
    t = np.asarray(result.puff.t_s, dtype=float)
    centre = np.asarray(result.puff.centre_m, dtype=float)
    radius = np.asarray(result.puff.radius_m, dtype=float)
    room_dims = room_box_from_volume(environment.room_volume_m3)
    effects = apply_room_effects(
        t, centre, radius, environment, room_dims_m=room_dims, reg=reg
    )
    result.puff.world_centre_m = effects["world_centre_m"]
    result.puff.ventilation_decay = effects["ventilation_decay"]
    result.puff.wind_offset_m = effects["wind_offset_m"]

    decay = np.asarray(effects["ventilation_decay"], dtype=float)
    idx_1s = int(np.argmin(np.abs(t - 1.0)))
    idx_10s = int(np.argmin(np.abs(t - 10.0)))
    t_10 = float(t[idx_10s]) if t.size else 0.0
    drift = float(environment.wind_speed_ms) * t_10
    forward = drift * math.cos(math.radians(float(environment.wind_direction_deg)))
    summary = dict(result.summary)
    summary.update(
        {
            "ventilation_decay_at_1s": float(decay[idx_1s]) if decay.size else 1.0,
            "ventilation_decay_at_10s": float(decay[idx_10s]) if decay.size else 1.0,
            "effective_airborne_after_1s": float(summary.get("airborne_after_1s", 0.0))
            * (float(decay[idx_1s]) if decay.size else 1.0),
            "effective_airborne_after_10s": float(summary.get("airborne_after_10s", 0.0))
            * (float(decay[idx_10s]) if decay.size else 1.0),
            "wind_drift_m_at_10s": drift,
            "wind_forward_component_m_at_10s": forward,
            "downwind_extent_p90_m": float(summary.get("range_p90_m", 0.0)) + forward,
            "wall_hit": bool(effects["wall_hit"]),
            "room_side_m": float(room_dims[0]) if room_dims else None,
        }
    )
    result.summary = summary
    if float(environment.wind_speed_ms) > 0.0:
        result.warnings.append(
            "Wind advection uses a uniform wind field; downwind extent = still-air "
            "puff extent + forward wind drift over the window (scenario estimate)."
        )
    if bool(effects["wall_hit"]):
        result.warnings.append(
            "Puff reaches the room wall within the window (cube-from-volume room). "
            "Wall deposition is flagged, not subtracted from airborne fractions."
        )
    return result


def _has_intervention(sneeze_input: SneezeInput) -> bool:
    iv = sneeze_input.intervention
    return (
        iv.mask != "none"
        or iv.head_bent
        or iv.tissue
        or abs(iv.head_angle_deg) > 0.0
    )
