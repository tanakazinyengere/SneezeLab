# Changelog

*Saving the World with each Sneeze.* Copyright (c) 2026 Tanaka Zinyengere and Snashco LLC

## [0.1.0] — Unreleased (target)

### Added
- Parameter registry with cited, versioned YAML (airflow, droplets, puff, reflex, baseline)
- Reflex model: trigger probability, bout size, inter-sneeze interval (placeholder priors, labelled)
- Airflow model: gamma-shaped velocity curve, spread angles, mouth geometry
- Droplet model: lognormal unimodal, lognormal bimodal, Pareto, Han bimodal
- Puff model: Bourouiba reduced-order puff, D²-law evaporation, Stokes fallout, room and wind effects
- Scenarios: masks, head angle, 8 game presets
- Simulation and seeded Monte Carlo with percentile outputs
- Unity, Unreal and Godot JSON export with mandatory credits and ethical-use notice
- CLI (`run`, `monte-carlo`, `validate`, `export`, `preset list`, `param list/show`)
- Streamlit demo
- Validation checks V-AIR, V-DROP, V-PUFF, V-MASK, V-HEAD, V-REPRO, V-SCHEMA, V-LIC
- Layered licensing: Apache-2.0 code, CC-BY-4.0 data and docs, Ethical Use Addendum, Trademark Notice, Commercial License, NOTICE, CITATION.cff

### Not included (v2)
- CFD backend (OpenFOAM / Basilisk, external optional)
- Continuous fallout model
- Two-puff interaction for bouts
- Audio or sneeze detection
- Real-time / GPU version, 3D visualisation
