"""Monte Carlo batch example.

    python examples/monte_carlo_sneeze.py

# SneezeLab - Copyright (c) 2026 Tanaka Zinyengere and Snashco LLC.
# Licensed under the Apache License, Version 2.0 and the SneezeLab Ethical Use Addendum.
"""

from __future__ import annotations

from sneezelab import SneezeInput, monte_carlo


def main() -> None:
    batch = monte_carlo(SneezeInput(seed=123, n_droplets=5000), n=2000)
    print(f"{batch.n_samples} sneezes, seed {batch.seed_used}")
    print(f"range p10/p50/p90/p95 m: {batch.range_p10_m:.2f} / {batch.range_p50_m:.2f} / "
          f"{batch.range_p90_m:.2f} / {batch.range_p95_m:.2f}")
    print(f"peak velocity p50/p90 m/s: {batch.peak_velocity_p50_ms:.2f} / "
          f"{batch.peak_velocity_p90_ms:.2f}")
    print(f"airborne after 1 s / 10 s: {batch.airborne_after_1s_p50:.2f} / "
          f"{batch.airborne_after_10s_p50:.2f}")


if __name__ == "__main__":
    main()
