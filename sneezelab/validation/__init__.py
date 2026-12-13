"""Automated validation checks (SPEC section 15). Any fail must fail CI.

# SneezeLab - Copyright (c) 2026 Tanaka Zinyengere and Snashco LLC.
# Licensed under the Apache License, Version 2.0 and the SneezeLab Ethical Use Addendum.
"""

from sneezelab.validation.checks import CheckResult, run_all, summarize
from sneezelab.validation.fixtures import fixture_input, fixture_result

__all__ = ["CheckResult", "run_all", "summarize", "fixture_input", "fixture_result"]
