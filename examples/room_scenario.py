"""Room scenario: ventilation, wind and a wall.

    python examples/room_scenario.py

# SneezeLab - Copyright (c) 2026 Tanaka Zinyengere and Snashco LLC.
# Licensed under the Apache License, Version 2.0 and the SneezeLab Ethical Use Addendum.
"""

from __future__ import annotations

import numpy as np

from sneezelab import Environment, SneezeInput, simulate
from sneezelab.puff.room import apply_room_effects


def main() -> None:
    sneeze_input = SneezeInput(
        environment=Environment(
            relative_humidity_pct=25.0,
            ventilation_label="poor",
            wind_speed_ms=0.5,
            wind_direction_deg=45.0,
            room_volume_m3=60.0,
        ),
        seed=11,
        n_droplets=4000,
    )
    result = simulate(sneeze_input)
    print(f"range p90: {result.summary['range_p90_m']:.2f} m")
    print(f"air changes/hour: {result.summary['air_changes_per_hour']}")
    print(f"airborne after 10 s: {result.summary['airborne_after_10s']:.2f}")

    effects = apply_room_effects(
        np.asarray(result.puff.t_s),
        np.asarray(result.puff.centre_m),
        np.asarray(result.puff.radius_m),
        sneeze_input.environment,
        room_dims_m=(8.0, 5.0, 3.0),
    )
    print(f"wall hit within 10 s: {effects['wall_hit']}")


if __name__ == "__main__":
    main()
