"""Reflex layer tests: monotonicity, caps and bout priors.

# SneezeLab - Copyright (c) 2026 Tanaka Zinyengere and Snashco LLC.
# Licensed under the Apache License, Version 2.0 and the SneezeLab Ethical Use Addendum.
"""

from __future__ import annotations

import numpy as np

from sneezelab.models import PersonProfile, Trigger
from sneezelab.reflex.bout import (
    bout_weights,
    sample_bout_size,
    sample_inter_sneeze_interval_s,
)
from sneezelab.reflex.triggers import trigger_probability


def test_probability_monotonic_in_intensity() -> None:
    person = PersonProfile(sensitivity=0.5)
    values = [
        trigger_probability(Trigger(type="dust", intensity=i), person) for i in (0.0, 0.25, 0.5, 0.9)
    ]
    assert values == sorted(values)


def test_probability_monotonic_in_sensitivity() -> None:
    trigger = Trigger(type="pollen", intensity=0.5)
    values = [
        trigger_probability(trigger, PersonProfile(sensitivity=s)) for s in (0.0, 0.5, 1.0)
    ]
    assert values == sorted(values)


def test_probability_never_certain_and_never_zero() -> None:
    extreme = Trigger(type="capsaicin", intensity=1.0)
    p = trigger_probability(extreme, PersonProfile(sensitivity=1.0))
    assert 0.02 <= p <= 0.95
    assert p < 1.0


def test_default_priors_are_reproduced() -> None:
    p = trigger_probability(Trigger(type="smoke", intensity=0.5), PersonProfile(sensitivity=0.5))
    assert abs(p - 0.55) < 1e-9


def test_bout_weights_sum_to_one() -> None:
    assert abs(sum(bout_weights()) - 1.0) < 1e-9


def test_bout_sizes_are_in_range() -> None:
    rng = np.random.default_rng(3)
    sizes = {sample_bout_size(rng=rng) for _ in range(400)}
    assert sizes <= {1, 2, 3, 4}
    assert 1 in sizes


def test_inter_sneeze_interval_bounds() -> None:
    rng = np.random.default_rng(4)
    gaps = [sample_inter_sneeze_interval_s(rng) for _ in range(500)]
    assert all(0.3 <= gap <= 5.0 for gap in gaps)
    assert abs(float(np.median(gaps)) - 1.2) < 0.5
