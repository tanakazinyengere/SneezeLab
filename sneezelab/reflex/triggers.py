"""Probability that a given provocation produces a sneeze.

HEURISTIC PRIORS, NOT CLINICAL PROBABILITIES. Monotonic in trigger intensity and in
person sensitivity, capped at 0.95 because the reflex layer must never claim certainty.

# SneezeLab - Copyright (c) 2026 Tanaka Zinyengere and Snashco LLC.
# Licensed under the Apache License, Version 2.0 and the SneezeLab Ethical Use Addendum.
"""

from __future__ import annotations

import numpy as np

from sneezelab.models import Environment, PersonProfile, Trigger
from sneezelab.parameters.registry import ParameterRegistry, registry


def trigger_probability(
    trigger: Trigger,
    person: PersonProfile | None = None,
    environment: Environment | None = None,
    reg: ParameterRegistry | None = None,
) -> float:
    """Probability in [floor, cap] that this trigger produces a sneeze.

    p = base(trigger.type) * (offset + sensitivity) * (offset + intensity), clamped.
    At the default sensitivity 0.5 and intensity 0.5 both factors are 1.0, so the
    published heuristic prior is reproduced exactly.
    """
    reg = reg or registry()
    person = person or PersonProfile()
    offset = reg.value("sensitivity_factor_offset")
    base = reg.trigger_probability(trigger.type)
    p = base * (offset + person.sensitivity) * (offset + trigger.intensity)
    return float(np.clip(p, reg.value("probability_floor"), reg.value("probability_cap")))


def will_sneeze(
    trigger: Trigger,
    person: PersonProfile | None = None,
    environment: Environment | None = None,
    rng: np.random.Generator | None = None,
    reg: ParameterRegistry | None = None,
) -> bool:
    """Draw a Bernoulli sample from :func:`trigger_probability`."""
    rng = rng or np.random.default_rng()
    p = trigger_probability(trigger, person, environment, reg)
    return bool(rng.random() < p)
