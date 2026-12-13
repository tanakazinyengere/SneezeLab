"""Regenerate docs/PARAMETERS.md from the parameter YAML files.

Usage: python scripts/gen_parameters_doc.py

# SneezeLab - Copyright (c) 2026 Tanaka Zinyengere and Snashco LLC.
# Licensed under the Apache License, Version 2.0 and the SneezeLab Ethical Use Addendum.
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from sneezelab.parameters.registry import GROUP_FILES, registry  # noqa: E402

HEADER = """# SneezeLab - Parameter Reference

Generated from `sneezelab/parameters/data/*.yaml` by `scripts/gen_parameters_doc.py`.
Do not edit by hand: edit the YAML and regenerate.

Every parameter carries its source. Where a value is a fit, an assumption or a
placeholder, the `Method` or `Warning` column says so. Nothing here is a clinical fact.

| Parameter | Value | Unit | Source | Method / warning |
| --- | --- | --- | --- | --- |
"""


def main() -> int:
    reg = registry()
    lines = [HEADER]
    for group in GROUP_FILES:
        lines.append(f"\n## {group.capitalize()}\n\n")
        lines.append("| Parameter | Value | Unit | Source | Method / warning |\n")
        lines.append("| --- | --- | --- | --- | --- |\n")
        for name, entry in reg.by_group(group).items():
            note = entry.warning or entry.method or ""
            note = note.replace("|", "/").replace("\n", " ")
            source = entry.source.replace("|", "/")
            lines.append(
                f"| `{name}` | {entry.value:g} | {entry.unit} | {source} | {note} |\n"
            )
    lines.append(
        "\n---\n\nParameter data is licensed CC-BY-4.0. Cite SneezeLab and the original "
        "paper for each value. See `LICENSE-DATA`.\n"
    )
    out = ROOT / "docs" / "PARAMETERS.md"
    out.write_text("".join(lines), encoding="utf-8")
    print(f"Wrote {out} with {len(reg.names())} parameters.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
