"""Evaporation by the D^2 law, including the terminal non-volatile nucleus.

    D^2(t) = D0^2 - k' * t          (until the nucleus diameter is reached)
    D_nv   = D0 * psi0^(1/3)

Humidity dependence is interpolated linearly between the dry and humid coefficients.
This is a simplified v1 treatment; it is not a full heat-and-mass-transfer solve.

# SneezeLab - Copyright (c) 2026 Tanaka Zinyengere and Snashco LLC.
# Licensed under the Apache License, Version 2.0 and the SneezeLab Ethical Use Addendum.
"""

from __future__ import annotations

import numpy as np

from sneezelab.parameters.registry import ParameterRegistry, registry


def humidity_fraction(relative_humidity_pct: float) -> float:
    """0.0 at dry (RH <= 20%), 1.0 at humid (RH >= 90%)."""
    return float(np.clip((relative_humidity_pct - 20.0) / 70.0, 0.0, 1.0))


def k_prime(
    relative_humidity_pct: float = 45.0,
    temperature_C: float = 20.0,
    reg: ParameterRegistry | None = None,
) -> float:
    """Effective evaporation coefficient in m^2/s."""
    reg = reg or registry()
    f = humidity_fraction(relative_humidity_pct)
    k_dry = reg.value("evaporation_dry")
    k_humid = reg.value("evaporation_humid")
    k = k_dry * (1.0 - f) + k_humid * f
    temp_scale = float(np.clip((temperature_C + 273.15) / 293.15, 0.75, 1.35))
    return float(k * temp_scale)


def nucleus_diameter_um(
    diameter_um: float, reg: ParameterRegistry | None = None
) -> np.ndarray | float:
    """Terminal diameter after all volatile mass has evaporated."""
    reg = reg or registry()
    psi0 = reg.value("nonvolatile_fraction")
    return np.asarray(diameter_um, dtype=float) * psi0 ** (1.0 / 3.0)


def evaporate_diameter(
    diameter_um: np.ndarray | float,
    t_s: np.ndarray | float,
    relative_humidity_pct: float = 45.0,
    temperature_C: float = 20.0,
    reg: ParameterRegistry | None = None,
) -> np.ndarray | float:
    """Droplet diameter in um after ``t_s`` seconds, floored at the nucleus size."""
    reg = reg or registry()
    k = k_prime(relative_humidity_pct, temperature_C, reg)
    psi0 = reg.value("nonvolatile_fraction")

    d0_m, t = np.broadcast_arrays(
        np.asarray(diameter_um, dtype=float) * 1e-6, np.asarray(t_s, dtype=float)
    )
    d0_m = np.abs(d0_m)
    t = np.clip(t, 0.0, None)
    nucleus = d0_m * psi0 ** (1.0 / 3.0)
    d = np.sqrt(np.clip(d0_m**2 - k * t, 0.0, None))
    out = np.maximum(d, nucleus) * 1e6
    if np.ndim(diameter_um) == 0 and np.ndim(t_s) == 0:
        return float(out)
    return out
