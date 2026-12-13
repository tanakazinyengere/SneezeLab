# Changelog

*Saving the World with each Sneeze.* Copyright (c) 2026 Tanaka Zinyengere and Snashco LLC

## [0.3.0] - Unreleased

### Added
- **Ballistic droplet tracking (`droplets/ballistic.py`).** Every sampled droplet is
  flown individually (Stokes drag with Cunningham correction, gravity, D^2-law
  evaporation, wind) from mouth height (`mouth_height_m`, a labelled assumption).
  Results land on `DropletStats` and in `summary`: landing-distance p50/p90,
  per-class landed fractions and median landing distances, airborne fraction at
  10 s. This is a deposition footprint, distinct from the puff-cloud extent.
- **Room effects wired into `simulate()` and `monte_carlo()`.** Ventilation decay
  `exp(-ACH*t/3600)`, wind drift and forward component, `downwind_extent_p90_m`,
  `effective_airborne_after_1s/10s`, and wall contact for a cube-from-volume room
  (`room_volume_m3`). `PuffTrajectory` gains `world_centre_m`,
  `ventilation_decay` and `wind_offset_m`; the Unity export carries the downwind
  extent, wind offsets, effective airborne fraction and ballistic footprint.
- **Monte Carlo room fields.** `effective_airborne_after_1s_p50`,
  `effective_airborne_after_10s_p50`, `ventilation_decay_at_10s`,
  `wind_drift_m_at_10s`, `downwind_extent_p90_m`.
- Validation checks V-CUNN-01, V-ROOM-01, V-ROOM-02, V-BAL-01 (35 checks total);
  `tests/test_room_ballistic.py`.

### Changed
- **`simulate()` puff now follows the velocity-curve integral** (implied volume),
  matching the joint Monte Carlo convention; `requested_volume_L` stays in the
  summary and a warning fires when the two differ by more than 50%. Headline
  ranges move ~1% for the reference sneeze.
- **Fixed the Cunningham slip correction** in `puff/fallout.py` to the textbook
  form `Cc = 1 + (2*lambda/D)*(1.257 + 0.4*exp(-1.1*D/(2*lambda)))` (the 0.4 term
  was outside the parentheses). Airborne fractions shift negligibly.
- Airborne fractions are documented as count-weighted, not mass-weighted.

## [0.2.0] — Unreleased

### Added
- **Joint Monte Carlo ensemble.** Every realisation resamples peak velocity, duration
  and peak time, integrates its own velocity curve into an implied exhaled volume, and
  drives the puff with that volume. `monte_carlo(..., joint=False)` restores the old
  peak-velocity-only ensemble and reports `ensemble="fixed"`.
- **Mask fit band.** With a mask on, the scenario range multiplier is sampled
  multiplicatively (`mask_fit_sigma`, a labelled SneezeLab assumption), and the batch
  reports `mask_multiplier_p10/p90` next to `range_p10..p95`.
- **Unmasked baseline in the same batch.** `baseline_range_p50_m`,
  `baseline_range_p90_m` and `range_reduction_ratio_p90` separate the mask effect from
  the natural spread of the ensemble.
- **Sensitivity ranking.** `sensitivity["range_p90_m"]` and
  `sensitivity["airborne_after_10s"]` give Spearman rank correlations for each sampled
  driver, sorted by strength, with the caveat that the drivers are correlated.
- **Airborne percentiles.** `airborne_after_1s_p10/p90` and
  `airborne_after_10s_p10/p90` alongside the medians.
- **Puff volume percentiles.** `implied_volume_p10/p50/p90_L`.
- Vectorised `puff_geometry_at` in `puff/bourouiba.py`; `range_at` now broadcasts
  peak velocity against exhaled volume and runs without a Python loop.
- Validation checks V-MC-01..V-MC-04 (reproducibility, seed stability, mask ordering,
  influence ranking); `tests/test_monte_carlo.py`; demo "Sneeze ensemble" panel; CLI
  readout of volume band, airborne band, mask comparison and influence ranking.
- `mask_fit_sigma` parameter (103 total).

### Changed
- Monte Carlo range percentiles use the volume implied by each sampled curve rather
  than the requested 1.0 L. Default p90 moves from 5.13 m to 5.20 m (+1.4%); the
  change is documented in `DECISIONS.md` #17.
- Version 0.2.0 in `config.py`, `pyproject.toml` and both result models.

### Verified (2026-12-13)
- 31 validation checks pass, 0 fail, 0 warn; 49 tests pass
- Same-seed batch identical; seed 12 vs 11 moves range p50 by 0.1%
- Surgical mask: p90 2.98 m vs 5.27 m unmasked (ratio 0.57)
- Range influence: peak velocity rho +0.98, implied volume +0.66, duration +0.16
- Masked batch influence: mask fit rho +0.97, peak velocity +0.27

## [0.1.0] — Unreleased (target)

### Added
- Parameter registry with cited, versioned YAML (airflow, droplets, puff, reflex, baseline)
- Reflex model: trigger probability, bout size, inter-sneeze interval (placeholder priors, labelled)
- Airflow model: gamma-shaped velocity curve, spread angles, mouth geometry
- Droplet model: lognormal unimodal, lognormal bimodal, gamma unimodal (moment-matched), Pareto, Han bimodal
- Puff model: Bourouiba reduced-order puff, D²-law evaporation, Stokes fallout, room and wind effects
- Scenarios: masks, head angle, 8 game presets
- Simulation and seeded Monte Carlo with percentile outputs
- Unity, Unreal and Godot JSON export with mandatory credits and ethical-use notice
- CLI (`run`, `monte-carlo`, `validate`, `export`, `preset list`, `param list/show`)
- Streamlit demo
- Validation checks V-AIR, V-DROP, V-PUFF, V-MASK, V-HEAD, V-REPRO, V-SCHEMA, V-LIC
- Layered licensing: Apache-2.0 code, CC-BY-4.0 data and docs, Ethical Use Addendum, Trademark Notice, Commercial License, NOTICE, CITATION.cff

### Verified (2026-12-13)
- 100 cited parameters loaded; 26 validation checks pass, 0 fail, 0 warn
- 42 tests pass (`python -m pytest`)
- Notebooks 01-06 generated by `scripts/build_notebooks.py`
- `docs/PARAMETERS.md` generated from the YAML by `scripts/gen_parameters_doc.py`
- Documented deviation: bimodal mixture weight is 0.85 (fitted to Han's overall GM
  74.4 um), not 0.5, because a 50/50 split gives a 147 um median. See `docs/VALIDATION.md`.

### Not included (v2)
- CFD backend (OpenFOAM / Basilisk, external optional)
- Continuous fallout model
- Two-puff interaction for bouts
- Audio or sneeze detection
- Real-time / GPU version, 3D visualisation
