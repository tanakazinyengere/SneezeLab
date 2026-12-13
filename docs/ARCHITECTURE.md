# SneezeLab Architecture

*Saving the World with each Sneeze.* Copyright (c) 2026 Tanaka Zinyengere and Snashco LLC

## Pipeline

```
TRIGGER → AIRFLOW → DROPLETS → PUFF / CLOUD → EVAPORATION → FALLOUT → ROOM
 reflex/   airflow/   droplets/    puff/         puff/         puff/     puff/
                              ↑ scenarios/ (masks, head angle, presets)
                              ↓ simulation/ (orchestrator + Monte Carlo)
                              ↓ export/ · cli/ · demo/   (thin layers, not core)
```

## Layers

1. **Core (Layer 1):** `parameters`, `reflex`, `airflow`, `droplets`, `puff`, `scenarios`, `simulation`, `validation`.
2. **Wrappers (Layer 2):** `export`, `cli`, `demo`.
3. **Apps (Layer 3):** Unity / Unreal / Godot scenes, classroom demos, ventilation tools — outside this repo.

## Module map

| Module | Responsibility | Key functions |
| --- | --- | --- |
| `parameters/registry.py` | Single source of truth for every constant | `get`, `value`, `list`, `validate_all`, `versions` |
| `reflex/` | Sneeze probability, bout size, interval | `trigger_probability`, `sample_bout_size`, `sample_inter_sneeze_interval_s` |
| `airflow/` | Velocity-time curve, spread angles, mouth geometry | `gamma_velocity_curve`, `sample_peak_velocity`, `sample_duration`, `mouth_area_m2`, `head_direction` |
| `droplets/` | Size and velocity distributions, classes | `sample_diameters`, `sample_droplet_velocities`, `droplet_stats` |
| `puff/bourouiba.py` | Cloud centre, radius, max extent | `puff_trajectory` |
| `puff/evaporation.py` | D²-law, nucleus formation | `evaporate_diameter` |
| `puff/fallout.py` | Stokes settling, discrete fallout | `is_fallen_out` |
| `puff/room.py` | Ventilation, wind, walls | `ventilation_decay`, `wind_advection`, `apply_room_effects` |
| `scenarios/` | Masks, head angle, environments, 8 presets | `apply_mask`, `load_preset` |
| `simulation/` | One sneeze, Monte Carlo, results | `simulate`, `monte_carlo` |
| `export/` | Game JSON with mandatory credits | `export_unity`, `export_unreal`, `export_godot` |
| `validation/` | CI checks against published values | `run_all_checks` |

## Design rules

- No physics constants outside `parameters/`.
- `rng = np.random.default_rng(seed)` passed explicitly; Monte Carlo uses spawned child seeds.
- Pydantic v2 models for all inputs and outputs.
- Every output is a distribution and labels what it is (air velocity vs droplet velocity vs plume front).
- Out-of-range inputs: warn, clamp, log. Never silently extrapolate.
- Exporters build credits from one function and refuse to write without it.
- v2 items (CFD backend, continuous fallout, two-puff interaction, audio detection, GPU) are documented TODOs, never built in v1.
