"""Result assembly helpers shared by the single-sneeze and Monte Carlo paths.

# SneezeLab - Copyright (c) 2026 Tanaka Zinyengere and Snashco LLC.
# Licensed under the Apache License, Version 2.0 and the SneezeLab Ethical Use Addendum.
"""

from __future__ import annotations

import numpy as np

from sneezelab.config import DISCLAIMER, MODEL_VERSION, credits
from sneezelab.models import Environment, MonteCarloResult, SneezeInput
from sneezelab.parameters.registry import ParameterRegistry, registry
from sneezelab.scenarios.environments import humidity_label_for


def percentile_summary(values: np.ndarray | list[float]) -> dict[str, float]:
    """p10 / p50 / p90 / p95 of a sample, as plain floats."""
    arr = np.asarray(values, dtype=float)
    return {
        "p10": float(np.percentile(arr, 10)),
        "p50": float(np.percentile(arr, 50)),
        "p90": float(np.percentile(arr, 90)),
        "p95": float(np.percentile(arr, 95)),
    }


def sound_radius_m(peak_velocity_ms: float, reg: ParameterRegistry | None = None) -> float:
    """GAME HEURISTIC audible radius. Not a measured acoustic quantity."""
    reg = reg or registry()
    return float(
        reg.value("sound_radius_base") + reg.value("sound_radius_gain") * peak_velocity_ms
    )


def build_warnings(
    sneeze_input: SneezeInput,
    peak_velocity_ms: float,
    duration_ms: float,
    implied_volume_L: float,
    environment: Environment,
    extra: list[str] | None = None,
    reg: ParameterRegistry | None = None,
) -> list[str]:
    """Collect every extrapolation / caveat that must travel with the result."""
    reg = reg or registry()
    warnings: list[str] = []

    peak_entry = reg.get("peak_velocity")
    if peak_entry.valid_range and not (
        peak_entry.valid_range[0] <= peak_velocity_ms <= peak_entry.valid_range[1]
    ):
        warnings.append(peak_entry.warning_outside_valid or "Peak velocity extrapolated.")
    elif peak_entry.range_min is not None and peak_entry.range_max is not None and not (
        peak_entry.range_min <= peak_velocity_ms <= peak_entry.range_max
    ):
        warnings.append(
            "Peak velocity outside the measured ensemble (9.88-23.5 m/s): extrapolation."
        )

    duration_entry = reg.get("duration")
    if duration_entry.valid_range and not (
        duration_entry.valid_range[0] <= duration_ms <= duration_entry.valid_range[1]
    ):
        warnings.append(duration_entry.warning_outside_valid or "Duration extrapolated.")

    if not (0.3 <= implied_volume_L <= 2.0):
        warnings.append(
            f"Implied exhaled volume {implied_volume_L:.2f} L is outside the validated "
            "0.3-2.0 L envelope; airflow is extrapolated."
        )

    volume_entry = reg.get("exhaled_volume")
    if volume_entry.valid_range and not (
        volume_entry.valid_range[0]
        <= sneeze_input.person.exhaled_volume_L
        <= volume_entry.valid_range[1]
    ):
        warnings.append("Requested exhaled volume outside 0.3-2.0 L.")

    humidity = environment.relative_humidity_pct
    if not (10.0 <= humidity <= 90.0):
        warnings.append("Relative humidity outside the 10-90% validation envelope.")
    if not (15.0 <= environment.temperature_C <= 30.0):
        warnings.append("Temperature outside the 15-30 C validation envelope.")

    age = sneeze_input.person.age_years
    if age is not None and age < 12:
        warnings.append(
            "Person under 12: the underlying ensembles are adults. Child results are "
            "EXTRAPOLATED and not validated."
        )
    if sneeze_input.droplet_distribution == "pareto":
        warnings.append(
            "Pareto tail is heavy; percentiles above p95 are unstable by construction."
        )
    if sneeze_input.n_droplets < 2000:
        warnings.append("Fewer than 2000 droplets: droplet percentiles are noisy.")

    warnings.extend(extra or [])
    warnings.append(
        "Puff max extent is a LOWER BOUND for farthest reach, not a maximum."
    )
    return warnings


def environment_label(environment: Environment, reg: ParameterRegistry | None = None) -> str:
    reg = reg or registry()
    return environment.humidity_label or humidity_label_for(environment.relative_humidity_pct, reg)


def empty_monte_carlo(
    n_samples: int, seed_used: int, range_pcts: dict[str, float]
) -> MonteCarloResult:
    """Mostly-zero Monte Carlo shell, used by tests and error paths."""
    return MonteCarloResult(
        n_samples=n_samples,
        seed_used=seed_used,
        range_p10_m=range_pcts["p10"],
        range_p50_m=range_pcts["p50"],
        range_p90_m=range_pcts["p90"],
        range_p95_m=range_pcts["p95"],
        airborne_after_1s_p50=0.0,
        airborne_after_10s_p50=0.0,
        peak_velocity_p50_ms=0.0,
        peak_velocity_p90_ms=0.0,
        duration_p50_ms=0.0,
        model_version=MODEL_VERSION,
        credits=credits(),
        disclaimer=DISCLAIMER,
    )
