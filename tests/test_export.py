"""Export tests: credits, schema and file output for all engines.

# SneezeLab - Copyright (c) 2026 Tanaka Zinyengere and Snashco LLC.
# Licensed under the Apache License, Version 2.0 and the SneezeLab Ethical Use Addendum.
"""

from __future__ import annotations

import json

import pytest

from sneezelab.config import DISCLAIMER, MOTTO
from sneezelab.export import ENGINES, export
from sneezelab.export.csv_export import export_csv
from sneezelab.export.godot_export import export_godot
from sneezelab.export.json_export import export_json
from sneezelab.export.unity_export import build_unity_payload, export_unity
from sneezelab.export.unreal_export import export_unreal
from sneezelab.validation.fixtures import fixture_result


@pytest.fixture(scope="module")
def result():  # type: ignore[no-untyped-def]
    return fixture_result(seed=91)


def test_unity_payload_contract(result) -> None:  # type: ignore[no-untyped-def]
    payload = build_unity_payload(result)
    for block in ("credits", "timing", "emission", "particles", "puff", "gameplay", "audio"):
        assert block in payload
    assert payload["credits"]["motto"] == MOTTO
    assert payload["credits"]["ethical_use"]
    assert payload["disclaimer"] == DISCLAIMER
    assert payload["timing"]["peak_velocity_ms"] > 0
    assert payload["puff"]["max_extent_is_lower_bound"] is True


def test_all_engines_write_json(tmp_path, result) -> None:  # type: ignore[no-untyped-def]
    for name, writer in (
        ("unity", export_unity),
        ("unreal", export_unreal),
        ("godot", export_godot),
    ):
        path = tmp_path / f"{name}.json"
        writer(result, path)
        payload = json.loads(path.read_text(encoding="utf-8"))
        assert payload["credits"]["project"] == "SneezeLab"
        assert name in payload["engine"]
        json.dumps(payload, allow_nan=False)


def test_full_json_and_csv(tmp_path, result) -> None:  # type: ignore[no-untyped-def]
    json_path = tmp_path / "result.json"
    payload = export_json(result, json_path)
    assert payload["seed_used"] == result.seed_used
    assert payload["credits"]["data_license"] == "CC-BY-4.0"

    csv_path = tmp_path / "result.csv"
    rows = export_csv(result, csv_path)
    text = csv_path.read_text(encoding="utf-8")
    assert "motto" in text and MOTTO in text
    assert len(rows) > 10


def test_dispatch(tmp_path, result) -> None:  # type: ignore[no-untyped-def]
    for fmt in ENGINES:
        path = tmp_path / f"out.{fmt}"
        export(result, fmt, str(path))
        assert path.exists()
    with pytest.raises(ValueError):
        export(result, "nope", str(tmp_path / "x"))
