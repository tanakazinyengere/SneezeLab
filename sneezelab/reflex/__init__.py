"""Reflex layer: probabilistic triggers and bouts. Never a diagnosis.

# SneezeLab - Copyright (c) 2026 Tanaka Zinyengere and Snashco LLC.
# Licensed under the Apache License, Version 2.0 and the SneezeLab Ethical Use Addendum.
"""

from sneezelab.reflex.bout import (
    sample_bout_size,
    sample_inter_sneeze_interval_s,
    sample_bout,
)
from sneezelab.reflex.triggers import trigger_probability, will_sneeze

__all__ = [
    "sample_bout",
    "sample_bout_size",
    "sample_inter_sneeze_interval_s",
    "trigger_probability",
    "will_sneeze",
]
