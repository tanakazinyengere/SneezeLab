"""Validation suite tests: the published checks must all pass or warn.

# SneezeLab - Copyright (c) 2026 Tanaka Zinyengere and Snashco LLC.
# Licensed under the Apache License, Version 2.0 and the SneezeLab Ethical Use Addendum.
"""

from __future__ import annotations

from sneezelab.validation.checks import run_all, summarize

EXPECTED_IDS = {
    "V-PARAM-00",
    "V-AIR-01",
    "V-AIR-02",
    "V-AIR-03",
    "V-AIR-04",
    "V-AIR-05",
    "V-AIR-06",
    "V-AIR-07",
    "V-AIR-08",
    "V-DROP-01",
    "V-DROP-02",
    "V-DROP-03",
    "V-DROP-04",
    "V-DROP-05",
    "V-PUFF-01",
    "V-PUFF-02",
    "V-PUFF-03",
    "V-PUFF-04",
    "V-PUFF-05",
    "V-MASK-01",
    "V-HEAD-01",
    "V-REPRO-01",
    "V-MC-01",
    "V-MC-02",
    "V-MC-03",
    "V-MC-04",
    "V-CUNN-01",
    "V-ROOM-01",
    "V-ROOM-02",
    "V-BAL-01",
    "V-SCHEMA-01",
    "V-LIC-01",
    "V-LIC-02",
    "V-LIC-03",
    "V-LIC-04",
}


def test_all_checks_run_and_none_fail() -> None:
    results = run_all()
    counts = summarize(results)
    assert counts["fail"] == 0, [r.as_dict() for r in results if r.status == "fail"]
    assert {r.id for r in results} == EXPECTED_IDS


def test_every_check_reports_expected_and_actual() -> None:
    for result in run_all():
        assert result.expected
        assert result.actual
        assert result.status in {"pass", "fail", "warn"}
