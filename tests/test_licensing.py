"""Licensing tests: files, headers, credits in output, demo footer.

# SneezeLab - Copyright (c) 2026 Tanaka Zinyengere and Snashco LLC.
# Licensed under the Apache License, Version 2.0 and the SneezeLab Ethical Use Addendum.
"""

from __future__ import annotations

from pathlib import Path

from sneezelab.config import (
    DISCLAIMER,
    LICENSE_FILES,
    MOTTO,
    PROJECT_ROOT,
    credits,
)
from sneezelab.export.unity_export import build_unity_payload
from sneezelab.validation.fixtures import fixture_result


def test_license_files_exist() -> None:
    missing = [name for name in LICENSE_FILES if not (PROJECT_ROOT / name).exists()]
    assert missing == []


def test_every_python_file_has_header() -> None:
    offenders: list[str] = []
    for path in PROJECT_ROOT.rglob("*.py"):
        if any(part in {".git", ".venv", "build", "dist"} for part in path.parts):
            continue
        text = path.read_text(encoding="utf-8", errors="ignore")
        if "Tanaka Zinyengere and Snashco LLC" not in text or "Apache" not in text:
            offenders.append(str(path.relative_to(PROJECT_ROOT)))
    assert offenders == []


def test_credits_block_is_complete() -> None:
    block = credits()
    for key in ("project", "motto", "authors", "copyright", "code_license", "data_license",
                "ethical_use", "repository", "citation"):
        assert block[key]
    assert block["motto"] == MOTTO
    assert block["code_license"] == "Apache-2.0"
    assert block["data_license"] == "CC-BY-4.0"


def test_exports_carry_credits_and_ethical_notice() -> None:
    payload = build_unity_payload(fixture_result(seed=101))
    assert payload["credits"] == credits()
    assert "nefarious" in str(payload["credits"]["ethical_use"]).lower()
    assert payload["disclaimer"] == DISCLAIMER


def test_demo_footer_has_required_copy() -> None:
    demo = Path(PROJECT_ROOT) / "sneezelab" / "demo" / "app.py"
    text = demo.read_text(encoding="utf-8")
    assert MOTTO in text
    assert "Snashco LLC" in text
    assert "not a medical device" in text
    assert "ETHICAL_USE" in text
