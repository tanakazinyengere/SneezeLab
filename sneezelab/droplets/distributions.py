"""Droplet size and velocity distributions (SPEC section 7).

Five distributions are supported. ``han_bimodal`` is the default and is an alias of
``lognormal_bimodal``, the Han et al. 2013 bimodal fit. ``gamma_unimodal`` is a
moment-matched gamma alternative to the unimodal log-normal: it has the same mean and
variance as ``lognormal_unimodal`` but a lighter left tail and no long right tail.

Mixture weight note: Han reports an overall geometric mean of 74.4 um for the bimodal
distribution. A 50/50 split of the two fitted peaks (GM 386.2 and 72.0 um) gives an
overall median near 147 um, which does not reproduce the paper's overall value. The
shipped weight for the small peak is therefore a fitted 0.85 (selectable), documented
in docs/VALIDATION.md as a fit, not a published number.

# SneezeLab - Copyright (c) 2026 Tanaka Zinyengere and Snashco LLC.
# Licensed under the Apache License, Version 2.0 and the SneezeLab Ethical Use Addendum.
"""

from __future__ import annotations

import numpy as np

from sneezelab.models import DropletStats
from sneezelab.parameters.registry import ParameterRegistry, registry

MIN_DIAMETER_UM = 1.0
MAX_DIAMETER_UM = 1000.0


def _lognormal(rng: np.random.Generator, n: int, gm: float, gsd: float) -> np.ndarray:
    sigma = float(np.log(max(gsd, 1.0000001)))
    return gm * np.exp(rng.normal(0.0, sigma, n))


def sample_diameters(
    n: int,
    distribution: str = "han_bimodal",
    rng: np.random.Generator | None = None,
    reg: ParameterRegistry | None = None,
) -> np.ndarray:
    """Sample ``n`` droplet diameters in micrometres."""
    reg = reg or registry()
    rng = rng or np.random.default_rng()
    n = int(n)

    if distribution == "lognormal_unimodal":
        d = _lognormal(
            rng, n, reg.value("unimodal_gm"), reg.value("unimodal_gsd")
        )
    elif distribution in ("lognormal_bimodal", "han_bimodal"):
        w2 = float(np.clip(reg.value("bimodal_weight_peak2"), 0.0, 1.0))
        pick_small = rng.random(n) < w2
        d = np.where(
            pick_small,
            _lognormal(rng, n, reg.value("bimodal_gm_peak2"), reg.value("bimodal_gsd_peak2")),
            _lognormal(rng, n, reg.value("bimodal_gm_peak1"), reg.value("bimodal_gsd_peak1")),
        )
    elif distribution == "gamma_unimodal":
        shape = reg.value("gamma_shape")
        scale = reg.value("gamma_scale")
        d = rng.gamma(shape=shape, scale=scale, size=n)
    elif distribution == "pareto":
        alpha = float(reg.params("pareto_B").get("alpha", 1.0))
        d_min = reg.value("pareto_d_min")
        u = np.clip(rng.random(n), 1e-12, 1.0 - 1e-12)
        d = d_min * np.power(u, -1.0 / alpha)
    else:
        raise ValueError(
            f"Unknown droplet distribution '{distribution}'. "
            "Use lognormal_unimodal, lognormal_bimodal, han_bimodal, gamma_unimodal "
            "or pareto."
        )

    return np.clip(d, MIN_DIAMETER_UM, MAX_DIAMETER_UM)


def sample_droplet_velocities(
    n: int,
    air_peak_velocity_ms: float = 15.9,
    rng: np.random.Generator | None = None,
    reg: ParameterRegistry | None = None,
) -> np.ndarray:
    """Sample droplet velocities in m/s.

    The base distribution is the PTV ensemble (median 3.0 m/s), scaled by the airflow
    peak so a gentle sneeze throws droplets slower than a violent one. The scaling is
    a scenario assumption; the base distribution is the measured part.
    """
    reg = reg or registry()
    rng = rng or np.random.default_rng()
    p = reg.params("droplet_velocity_median")
    base = reg.value("droplet_velocity_median") * np.exp(
        rng.normal(0.0, p.get("sigma", 0.55), int(n))
    )
    scale = float(np.clip(0.45 + 0.55 * (air_peak_velocity_ms / 15.9), 0.3, 1.6))
    return np.clip(base * scale, p["low"], p["high"])


def droplet_class(diameter_um: float, reg: ParameterRegistry | None = None) -> str:
    """Small (<5 um), mid (5-100 um) or large (>100 um)."""
    reg = reg or registry()
    if diameter_um < reg.value("small_mid_split"):
        return "small"
    if diameter_um <= reg.value("mid_large_split"):
        return "mid"
    return "large"


def droplet_stats(
    diameters_um: np.ndarray,
    velocities_ms: np.ndarray,
    reg: ParameterRegistry | None = None,
) -> DropletStats:
    """Reduce a droplet sample to the reported statistics."""
    reg = reg or registry()
    d = np.asarray(diameters_um, dtype=float)
    v = np.asarray(velocities_ms, dtype=float)
    small_split = reg.value("small_mid_split")
    mid_split = reg.value("mid_large_split")
    n = int(d.size)
    return DropletStats(
        n_droplets=n,
        diameter_median_um=float(np.median(d)),
        diameter_p10_um=float(np.percentile(d, 10)),
        diameter_p90_um=float(np.percentile(d, 90)),
        diameter_mean_um=float(np.mean(d)),
        fraction_small_lt_5um=float(np.mean(d < small_split)),
        fraction_mid_5_to_100um=float(np.mean((d >= small_split) & (d <= mid_split))),
        fraction_large_gt_100um=float(np.mean(d > mid_split)),
        velocity_mean_ms=float(np.mean(v)),
        velocity_p90_ms=float(np.percentile(v, 90)),
        velocity_max_ms=float(np.max(v)),
        droplet_cone_deg=reg.value("droplet_cone"),
    )
