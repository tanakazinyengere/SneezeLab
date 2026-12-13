"""Export layer: game-engine-ready JSON/CSV with credits and the ethical notice.

# SneezeLab - Copyright (c) 2026 Tanaka Zinyengere and Snashco LLC.
# Licensed under the Apache License, Version 2.0 and the SneezeLab Ethical Use Addendum.
"""

from sneezelab.export.csv_export import export_csv
from sneezelab.export.godot_export import build_godot_payload, export_godot
from sneezelab.export.json_export import export_json, result_to_dict
from sneezelab.export.unity_export import build_unity_payload, export_unity
from sneezelab.export.unreal_export import build_unreal_payload, export_unreal

ENGINES = {
    "unity": export_unity,
    "unreal": export_unreal,
    "godot": export_godot,
    "json": export_json,
    "csv": export_csv,
}


def export(result, fmt: str, path: str):  # type: ignore[no-untyped-def]
    """Dispatch to one of the exporters by name."""
    try:
        fn = ENGINES[fmt]
    except KeyError as exc:
        raise ValueError(f"Unknown export format '{fmt}'. Use: {', '.join(ENGINES)}") from exc
    return fn(result, path)


__all__ = [
    "ENGINES",
    "build_godot_payload",
    "build_unity_payload",
    "build_unreal_payload",
    "export",
    "export_csv",
    "export_godot",
    "export_json",
    "export_unity",
    "export_unreal",
    "result_to_dict",
]
