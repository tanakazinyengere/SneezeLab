"""Export a game preset for Unity, Unreal and Godot.

    python examples/game_preset_export.py

# SneezeLab - Copyright (c) 2026 Tanaka Zinyengere and Snashco LLC.
# Licensed under the Apache License, Version 2.0 and the SneezeLab Ethical Use Addendum.
"""

from __future__ import annotations

from pathlib import Path

from sneezelab import simulate
from sneezelab.export import export


def main() -> None:
    out_dir = Path("output")
    for preset in ("normal_sneeze", "masked_sneeze", "outdoor_windy_sneeze"):
        result = simulate(preset=preset, seed=7)
        for fmt in ("unity", "unreal", "godot"):
            path = out_dir / f"{preset}_{fmt}.json"
            export(result, fmt, str(path))
            print(f"wrote {path}")
    print("Credits and the ethical-use notice are embedded in every file.")


if __name__ == "__main__":
    main()
