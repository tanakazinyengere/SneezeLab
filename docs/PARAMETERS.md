# SneezeLab - Parameter Reference

Generated from `sneezelab/parameters/data/*.yaml` by `scripts/gen_parameters_doc.py`.
Do not edit by hand: edit the YAML and regenerate.

Every parameter carries its source. Where a value is a fit, an assumption or a
placeholder, the `Method` or `Warning` column says so. Nothing here is a clinical fact.

| Parameter | Value | Unit | Source | Method / warning |
| --- | --- | --- | --- | --- |

## Airflow

| Parameter | Value | Unit | Source | Method / warning |
| --- | --- | --- | --- | --- |
| `peak_velocity` | 15.9 | m/s | Han et al. 2021, Building and Environment | High-frequency PIV at 2986 Hz |
| `peak_time` | 20 | ms | Han et al. 2021, Building and Environment (PVT) |  |
| `duration` | 430 | ms | Han et al. 2021, Building and Environment (SDT) |  |
| `spread_vertical` | 15.1 | deg | Han et al. 2021, Building and Environment |  |
| `spread_horizontal` | 15.4 | deg | Han et al. 2021, Building and Environment |  |
| `mouth_width_male` | 0.047 | m | Han et al. 2021, Building and Environment |  |
| `mouth_width_female` | 0.039 | m | Han et al. 2021, Building and Environment |  |
| `mouth_height_ratio` | 0.5 | ratio | SneezeLab assumption, ellipse mouth model | Ellipse aspect assumption: mouth half-height = 0.5 x half-width. Documented assumption. |
| `exhaled_volume` | 1 | L | Liu et al. 2021, Physics of Fluids (1 L exhalation) |  |
| `rise_power` | 2 | exponent | Han et al. 2021 shape, SneezeLab fit | Quadratic rise fitted to the Han qualitative gamma shape (fast rise, slow decay). |
| `decay_quarters` | 4 | count | Han et al. 2021 shape, SneezeLab fit | Exponential decay time constant = (duration - peak_time) / 4, so v(duration) ~ 2% of peak. |
| `room_temperature_study` | 24 | C | Han et al. 2021 study conditions |  |
| `room_humidity_study` | 42.5 | percent_RH | Han et al. 2021 study conditions (40-45%) |  |
| `mouth_height_m` | 1.6 | m | SneezeLab assumption (typical standing adult) | Mouth height is an assumed standing-adult value, not a measured ensemble statistic. |

## Droplets

| Parameter | Value | Unit | Source | Method / warning |
| --- | --- | --- | --- | --- |
| `unimodal_gm` | 360.1 | um | Han et al. 2013, droplet size distribution (unimodal) |  |
| `unimodal_gsd` | 1.5 | ratio | Han et al. 2013, droplet size distribution (unimodal) |  |
| `gamma_shape` | 5.5963 | ratio | SneezeLab moment match to Han et al. 2013 unimodal log-normal | Derived parameter: reproduces the log-normal mean and variance, not the paper's fitted PDF. |
| `gamma_scale` | 69.8583 | um | SneezeLab moment match to Han et al. 2013 unimodal log-normal | scale = variance / mean of the Han 2013 unimodal log-normal. |
| `bimodal_gm_overall` | 74.4 | um | Han et al. 2013, droplet size distribution (bimodal overall) |  |
| `bimodal_gsd_overall` | 1.7 | ratio | Han et al. 2013, droplet size distribution (bimodal overall) |  |
| `bimodal_gm_peak1` | 386.2 | um | Han et al. 2013, droplet size distribution (large peak) |  |
| `bimodal_gsd_peak1` | 1.8 | ratio | Han et al. 2013, droplet size distribution (large peak) |  |
| `bimodal_gm_peak2` | 72 | um | Han et al. 2013, droplet size distribution (small peak) |  |
| `bimodal_gsd_peak2` | 1.5 | ratio | Han et al. 2013, droplet size distribution (small peak) |  |
| `bimodal_weight_peak2` | 0.85 | fraction | SneezeLab fit to Han et al. 2013 | Mixture weight is a fitted parameter, not a published value. |
| `pareto_B` | 0.061 | m | Liu et al. 2021, N(D) = B / D^2 |  |
| `pareto_d_min` | 1 | um | Liu et al. 2021, droplet diameter range |  |
| `pareto_d_max` | 1000 | um | Liu et al. 2021, droplet diameter range |  |
| `ejected_volume` | 13.2 | uL | Liu et al. 2021, 1 L exhalation at 20 m/s |  |
| `ejected_droplet_count` | 61650 | count | Liu et al. 2021, 1 L exhalation at 20 m/s |  |
| `droplet_velocity_median` | 3 | m/s | Han et al. 2021, particle tracking velocimetry (35 sneezes, 4 subjects) |  |
| `droplet_fast_threshold` | 8 | m/s | Han et al. 2021, particle tracking velocimetry | Fewer than 10% of droplets exceed 8 m/s in the PTV measurements. |
| `droplet_max_velocity_avg` | 16.5 | m/s | Han et al. 2021, particle tracking velocimetry |  |
| `droplet_cone` | 100 | deg | Han et al. 2021, particle tracking velocimetry | Droplets spread far wider than the 15 degree airflow cone. Do not conflate the two. |
| `small_mid_split` | 5 | um | Aerosol convention, <5 um stays airborne |  |
| `mid_large_split` | 100 | um | Aerosol convention, >100 um is ballistic |  |

## Puff

| Parameter | Value | Unit | Source | Method / warning |
| --- | --- | --- | --- | --- |
| `entrainment_alpha` | 0.24 | ratio | Liu et al. 2021 / Bourouiba 2014 puff theory | Entrainment coefficient of the turbulent puff. |
| `drag_C` | 0.22 | ratio | Liu et al. 2021 / Bourouiba 2014 puff theory |  |
| `virtual_origin_time` | 0.002 | s | Liu et al. 2021 calibration | One calibration, not a universal constant (Liu et al.). |
| `virtual_origin_distance` | 0.26 | m | Liu et al. 2021 calibration | One calibration, not a universal constant (Liu et al.). |
| `injection_time` | 0.085 | s | Liu et al. 2021 calibration | Ejection phase 0-150 ms is jet-like; puff phase follows. |
| `injection_distance` | 0.33 | m | Liu et al. 2021 calibration |  |
| `growth_k4` | 27.7 | m^4/s | SneezeLab fit to Bourouiba 2014 puff scaling | Reduced-order fit. Treat trajectory as an estimate, not a prediction. |
| `evaporation_dry` | 2.5e-07 | m^2/s | Liu et al. 2021 humidity study | D^2-law effective coefficient at dry conditions (RH <= 20%). |
| `evaporation_humid` | 1e-09 | m^2/s | Liu et al. 2021 humidity study | D^2-law effective coefficient at humid conditions (RH >= 90%). |
| `nonvolatile_fraction` | 0.01 | fraction | Liu et al. 2021, dry > 4x nuclei vs humid | psi0 = 1%: terminal nucleus diameter D_nv = D0 * psi0^(1/3). |
| `gravity` | 9.81 | m/s^2 | Standard gravity |  |
| `air_dynamic_viscosity` | 1.81e-05 | Pa*s | Air at 20 C, standard value |  |
| `droplet_density` | 1000 | kg/m^3 | Water-like respiratory fluid density |  |
| `air_mean_free_path` | 6.8e-08 | m | Air at standard conditions (Cunningham slip correction) |  |
| `simulation_end_time` | 10 | s | SneezeLab convention | v1 reports 0-10 s. Longer rooms are extrapolation. |
| `simulation_samples` | 201 | count | SneezeLab convention |  |

## Reflex

| Parameter | Value | Unit | Source | Method / warning |
| --- | --- | --- | --- | --- |
| `trigger_dust` | 0.35 | probability | SneezeLab heuristic prior (placeholder, needs validation data) | Placeholder prior, not a clinical probability. |
| `trigger_pollen` | 0.45 | probability | SneezeLab heuristic prior (placeholder, needs validation data) | Placeholder prior, not a clinical probability. |
| `trigger_smoke` | 0.55 | probability | SneezeLab heuristic prior (placeholder, needs validation data) | Placeholder prior, not a clinical probability. |
| `trigger_capsaicin` | 0.8 | probability | SneezeLab heuristic prior (placeholder, needs validation data) | Placeholder prior, not a clinical probability. |
| `trigger_cold_air` | 0.25 | probability | SneezeLab heuristic prior (placeholder, needs validation data) | Placeholder prior, not a clinical probability. |
| `trigger_bright_light` | 0.2 | probability | SneezeLab heuristic prior (placeholder, needs validation data) | Placeholder prior, not a clinical probability. |
| `trigger_allergen` | 0.6 | probability | SneezeLab heuristic prior (placeholder, needs validation data) | Placeholder prior, not a clinical probability. |
| `trigger_infection` | 0.5 | probability | SneezeLab heuristic prior (placeholder, needs validation data) | Placeholder prior, not a clinical probability. |
| `trigger_unknown` | 0.15 | probability | SneezeLab heuristic prior (placeholder, needs validation data) | Placeholder prior, not a clinical probability. |
| `trigger_custom` | 0.3 | probability | SneezeLab heuristic prior (placeholder, needs validation data) | Placeholder prior, not a clinical probability. |
| `probability_cap` | 0.95 | probability | SneezeLab design constraint | The reflex layer must never claim certainty. |
| `probability_floor` | 0.02 | probability | SneezeLab design constraint |  |
| `bout_p_single` | 0.55 | probability | SneezeLab placeholder prior | Placeholder prior, not a published distribution. |
| `bout_p_double` | 0.3 | probability | SneezeLab placeholder prior | Placeholder prior, not a published distribution. |
| `bout_p_triple` | 0.1 | probability | SneezeLab placeholder prior | Placeholder prior, not a published distribution. |
| `bout_p_quad` | 0.05 | probability | SneezeLab placeholder prior | Placeholder prior, not a published distribution. |
| `inter_sneeze_median` | 1.2 | s | SneezeLab placeholder prior | Placeholder prior, not a published distribution. |
| `sensitivity_factor_offset` | 0.5 | probability | SneezeLab design constraint | Multiplier 0.5 + sensitivity keeps a low-sensitivity person possible, never zero. |
| `baseline_daily_sneezes` | 4 | count/day | Hansen & Mygind 2002 | Upper bound: >95% of 80 people had <4 sneezes + nose blows per day (diary, not acoustic). |

## Baseline

| Parameter | Value | Unit | Source | Method / warning |
| --- | --- | --- | --- | --- |
| `temperature_default` | 20 | C | SneezeLab baseline (indoor reference condition) |  |
| `humidity_default` | 45 | percent_RH | Han et al. 2021 study conditions |  |
| `humidity_dry_threshold` | 30 | percent_RH | SneezeLab labelling convention | Below 30% RH is reported as 'dry'; above 60% as 'humid'. |
| `humidity_humid_threshold` | 60 | percent_RH | SneezeLab labelling convention |  |
| `ach_still` | 0.3 | air_changes_per_hour | SneezeLab ventilation convention (still room) |  |
| `ach_poor` | 1 | air_changes_per_hour | SneezeLab ventilation convention (poor ventilation) |  |
| `ach_normal` | 3 | air_changes_per_hour | SneezeLab ventilation convention (typical room) |  |
| `ach_well_ventilated` | 6 | air_changes_per_hour | SneezeLab ventilation convention (well ventilated) |  |
| `ach_outdoor` | 12 | air_changes_per_hour | SneezeLab ventilation convention (outdoor / infinite dilution) |  |
| `sound_radius_base` | 2 | m | SneezeLab game heuristic | Audible radius is a gameplay heuristic, not a measured acoustic quantity. |
| `sound_radius_gain` | 0.55 | m_per_m_per_s | SneezeLab game heuristic | Audible radius is a gameplay heuristic, not a measured acoustic quantity. |
| `germane_safe_distance` | 4 | m | Pendar & Pascoa 2020 | Context-specific, not a universal safe distance. |

## Interventions

| Parameter | Value | Unit | Source | Method / warning |
| --- | --- | --- | --- | --- |
| `none_range` | 1 | multiplier | Baseline |  |
| `cloth_range` | 0.55 | multiplier | Pendar & Pascoa 2020, OpenFOAM scenario multipliers | Scenario multiplier, not a filtration efficiency. |
| `cloth_spread` | 1.8 | multiplier | Pendar & Pascoa 2020, edge leakage increases lateral spread | Scenario multiplier, not a measured spread. |
| `cloth_leak` | 0.25 | fraction | Pendar & Pascoa 2020, edge leakage | Scenario multiplier, not a filtration efficiency. |
| `surgical_range` | 0.45 | multiplier | Pendar & Pascoa 2020, OpenFOAM scenario multipliers | Scenario multiplier, not a filtration efficiency. |
| `surgical_spread` | 1.6 | multiplier | Pendar & Pascoa 2020, edge leakage | Scenario multiplier, not a measured spread. |
| `surgical_leak` | 0.15 | fraction | Pendar & Pascoa 2020, edge leakage | Scenario multiplier, not a filtration efficiency. |
| `n95_range` | 0.3 | multiplier | Pendar & Pascoa 2020, OpenFOAM scenario multipliers | Scenario multiplier, NOT a 95% protection claim. |
| `n95_spread` | 1.4 | multiplier | Pendar & Pascoa 2020, edge leakage | Scenario multiplier, not a measured spread. |
| `n95_leak` | 0.05 | fraction | Pendar & Pascoa 2020, edge leakage | Scenario multiplier, not a filtration efficiency. |
| `hand_range` | 0.5 | multiplier | Pendar & Pascoa 2020, OpenFOAM scenario multipliers | Hand block, direction down 30 degrees. |
| `hand_direction_down` | 30 | deg | Pendar & Pascoa 2020 |  |
| `hand_leak` | 0.3 | fraction | Pendar & Pascoa 2020 |  |
| `elbow_range` | 0.55 | multiplier | Pendar & Pascoa 2020, OpenFOAM scenario multipliers | Elbow block, direction down 45 degrees. |
| `elbow_direction_down` | 45 | deg | Pendar & Pascoa 2020 |  |
| `elbow_leak` | 0.2 | fraction | Pendar & Pascoa 2020 |  |
| `head_bent_area` | 0.75 | multiplier | Pendar & Pascoa 2020 | Head bent down: contamination area ~0.75x baseline (Pendar & Pascoa). |
| `head_bent_range` | 0.85 | multiplier | Pendar & Pascoa 2020 (range 0.85x, area 0.75x) |  |
| `head_bent_angle` | 45 | deg | Pendar & Pascoa 2020 |  |
| `tissue_range` | 0.25 | multiplier | SneezeLab scenario multiplier (no tissue data) | No measured tissue data. Scenario multiplier only. |
| `mask_fit_sigma` | 0.25 | lognormal sigma | SneezeLab assumption: Pendar & Pascoa 2020 report point multipliers, not fit distributions | Fit variability is an assumption, not a measured distribution. Mask factors stay scenario multipliers. |

---

Parameter data is licensed CC-BY-4.0. Cite SneezeLab and the original paper for each value. See `LICENSE-DATA`.
