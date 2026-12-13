"""Sneeze bout size and spacing.

PLACEHOLDER PRIORS. The bout distribution is a documented placeholder that needs
validation data; it is never presented as a published fact.

# SneezeLab - Copyright (c) 2026 Tanaka Zinyengere and Snashco LLC.
# Licensed under the Apache License, Version 2.0 and the SneezeLab Ethical Use Addendum.
"""

from __future__ import annotations

import numpy as np

from sneezelab.parameters.registry import ParameterRegistry, registry


def bout_weights(reg: ParameterRegistry | None = None) -> list[float]:
    """Placeholder prior over bout sizes 1, 2, 3, 4+."""
    reg = reg or registry()
    weights = [
        reg.value("bout_p_single"),
        reg.value("bout_p_double"),
        reg.value("bout_p_triple"),
        reg.value("bout_p_quad"),
    ]
    total = sum(weights)
    return [w / total for w in weights]


def sample_bout_size(
    p_single: float | None = None,
    rng: np.random.Generator | None = None,
    reg: ParameterRegistry | None = None,
) -> int:
    """Sample how many sneezes are in this bout.

    ``p_single`` (if given) replaces the prior probability of a single sneeze; the
    remaining mass keeps the same 2 / 3 / 4+ ratio.
    """
    reg = reg or registry()
    rng = rng or np.random.default_rng()
    weights = bout_weights(reg)
    if p_single is not None:
        p1 = float(np.clip(p_single, 0.0, 0.99))
        rest = [w / (1.0 - weights[0]) for w in weights[1:]]
        weights = [p1] + [(1.0 - p1) * r for r in rest]
    return int(rng.choice([1, 2, 3, 4], p=weights))


def sample_inter_sneeze_interval_s(
    rng: np.random.Generator | None = None, reg: ParameterRegistry | None = None
) -> float:
    """Seconds between sneezes in a bout: lognormal, median 1.2 s, clipped 0.3-5.0 s."""
    reg = reg or registry()
    rng = rng or np.random.default_rng()
    p = reg.params("inter_sneeze_median")
    value = reg.value("inter_sneeze_median") * float(np.exp(rng.normal(0.0, p.get("sigma", 0.5))))
    return float(np.clip(value, p["low"], p["high"]))


def sample_bout(
    rng: np.random.Generator | None = None,
    p_single: float | None = None,
    reg: ParameterRegistry | None = None,
) -> dict[str, object]:
    """Sample a full bout: sizes and the gaps between the sneezes."""
    rng = rng or np.random.default_rng()
    n = sample_bout_size(p_single, rng, reg)
    gaps = [sample_inter_sneeze_interval_s(rng, reg) for _ in range(max(n - 1, 0))]
    return {
        "n_sneezes": n,
        "inter_sneeze_intervals_s": gaps,
        "total_duration_s": float(sum(gaps)),
        "note": "Bout priors are placeholders pending validation data.",
    }
