"""Basic single-sneeze example.

    python examples/basic_sneeze.py

# SneezeLab - Copyright (c) 2026 Tanaka Zinyengere and Snashco LLC.
# Licensed under the Apache License, Version 2.0 and the SneezeLab Ethical Use Addendum.
"""

from __future__ import annotations

from sneezelab import MOTTO, simulate


def main() -> None:
    result = simulate(preset="normal_sneeze", seed=42)
    print(MOTTO)
    print(f"peak {result.velocity_curve.peak_velocity_ms:.1f} m/s, "
          f"duration {result.velocity_curve.duration_ms:.0f} ms")
    print(f"range p50/p90/p95: {result.summary['range_p50_m']:.2f} / "
          f"{result.summary['range_p90_m']:.2f} / {result.summary['range_p95_m']:.2f} m")
    print(f"airborne after 1 s: {result.summary['airborne_after_1s']:.2f}, "
          f"after 10 s: {result.summary['airborne_after_10s']:.2f}")
    print(f"droplet median: {result.droplets.diameter_median_um:.0f} um "
          f"(small {result.droplets.fraction_small_lt_5um:.0%})")
    for warning in result.warnings:
        print(f"warning: {warning}")


if __name__ == "__main__":
    main()
