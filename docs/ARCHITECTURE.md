# SneezeLab - Architecture

One interface, four physical layers, one parameter registry.

```
TRIGGER -> AIRFLOW -> DROPLETS -> PUFF / CLOUD -> EVAPORATION + FALLOUT
                    \_____________________________/
                              sim ulate()
```

## Module map

| Module | Responsibility | Key entry points |
| --- | --- | --- |
| `sneezelab.config` | Identity, credits, disclaimer, license file list | `credits()`, `DISCLAIMER` |
| `sneezelab.models` | Pydantic v2 inputs and outputs (`.model_dump()`, JSON schema) | `SneezeInput`, `SneezeResult`, `MonteCarloResult` |
| `sneezelab.parameters` | Single source of truth for every constant | `registry()`, `ParameterRegistry` |
| `sneezelab.reflex` | Trigger probability, bout size, inter-sneeze gap | `trigger_probability`, `sample_bout` |
| `sneezelab.airflow` | Velocity-time curve, mouth geometry, cone | `velocity_curve`, `mouth_area_m2`, `initial_cone` |
| `sneezelab.droplets` | Five size distributions, velocities, classes, ballistic tracking | `sample_diameters`, `droplet_stats`, `track_droplets` |
| `sneezelab.puff` | Puff scalings, D² evaporation, fallout, room | `puff_trajectory`, `puff_geometry_at`, `evaporate_diameter`, `airborne_fractions` |
| `sneezelab.scenarios` | Presets, masks, environments | `get_preset`, `apply_intervention` |
| `sneezelab.simulation` | Orchestration, joint ensemble, percentiles, sensitivity | `simulate`, `monte_carlo` |
| `sneezelab.export` | JSON / CSV / Unity / Unreal / Godot | `export`, `build_unity_payload` |
| `sneezelab.validation` | Published checks, pass/fail/warn | `run_all` |
| `sneezelab.cli` | `sneezelab run / monte-carlo / validate / export / preset / param` | `main` |
| `sneezelab.demo` | Streamlit sliders and charts | `demo/app.py` |

## Design rules

1. **No hardcoded physics outside the registry.** Every constant is loaded from
   `sneezelab/parameters/data/*.yaml` with `value`, `unit`, `source`, `source_url`,
   `version`, `last_reviewed`. If a number has no source, it is labelled as a
   SneezeLab assumption or a placeholder.
2. **Everything is a distribution.** Results report p10 / p50 / p90 / p95 and always
   carry `seed_used`, so any number can be reproduced exactly.
3. **Credits travel with the data.** `credits()` is injected into every result and
   every export; `require_credits()` refuses to emit a payload without the motto and
   the ethical-use notice.
4. **Warnings are part of the output.** Extrapolation (peak velocity, duration,
   volume, humidity, temperature, children), placeholder priors and mask semantics
   all surface in `result.warnings`, not in a comment nobody reads.
5. **`max_extent_m` is a lower bound.** Turbulent puffs exceed the reduced-order
   prediction; every result says so in `summary` and `warnings`.
6. **Uncertainty is ranked, not invented.** Monte Carlo reports which sampled driver
   moves the output, and labels correlation as a ranking rather than a variance
   decomposition.

## Data flow of one sneeze

1. `resolve_input` merges a preset or an explicit `SneezeInput` and pins the seed.
2. Airflow: sample peak velocity, duration and peak time (or use pinned values);
   build the velocity curve; integrate it against the mouth ellipse to get an
   implied exhaled volume and warn outside 0.3-2.0 L.
3. Droplets: sample diameters and velocities; reduce to statistics and size classes.
4. Puff: integrate the `t^(1/4)` puff scaling to 10 s; evaporate by the D² law while
   integrating settling versus cloud radius to get airborne and deposited fractions.
5. Percentiles: the single-sneeze path resamples the peak-velocity ensemble at the fixed
   scenario volume; `monte_carlo()` instead resamples the whole airflow curve per
   realisation, integrates it to an implied volume, samples mask fit, and reports
   p10/p50/p90/p95 plus the unmasked baseline and a rank-influence table.
6. Assembly: `SneezeResult` with credits, parameter versions, warnings and disclaimer.

## Extension points

- **New parameter:** add an entry to the right YAML and regenerate
  `docs/PARAMETERS.md` with `python scripts/gen_parameters_doc.py`.
- **New preset:** add to `_PRESETS` in `sneezelab/scenarios/presets.py` plus any
  caveat to `PRESET_WARNINGS`; the CLI picks it up automatically.
- **New engine exporter:** add `build_<engine>_payload` using `base_payload`, then
  register it in `sneezelab/export/__init__.py:ENGINES`.
- **CFD (v2):** `sneezelab/droplets/formation.py` already names the sheet/ligament
  breakup physics and the Dimensionless groups; `formation_model` is the switch.
- **New ensemble driver:** sample it inside `monte_carlo()` and add it to the `drivers`
  dict; the sensitivity table and CLI readout pick it up automatically.

## Deliberate non-goals in v1

No diagnosis, no infection classifier, no photic-sneeze genetics, no microphone or
audio, no CFD solve, no neural model, no engine SDK dependency.
