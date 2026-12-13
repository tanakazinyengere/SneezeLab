# SneezeLab - Game Integration

A sneeze as a gameplay event: timing for animation, a cone for particles, a radius for
contamination, and an audible radius for stealth. Everything below comes straight out
of `sneezelab.export.build_unity_payload`.

```python
from sneezelab import simulate, export_unity

result = simulate(preset="violent_allergy_indoor_dry", seed=1)
export_unity(result, "Assets/SneezePresets/violent_allergy.json")
```

Credits and the ethical-use notice are embedded and cannot be stripped:
`require_credits()` raises rather than emit a file without them.

## 1. Contamination zone

Use **p90** as the gameplay radius and **p50** as the visual radius. Never use a single
number: the spread is the point.

| Key | Meaning |
| --- | --- |
| `gameplay.contamination_radius_m` | visual radius (p50) |
| `gameplay.contamination_radius_p90_m` | gameplay radius (p90) - who gets exposed |
| `puff.max_extent_p50_m` / `_p90_m` / `_p95_m` | the same numbers before intervention scaling |

`max_extent` is a **lower bound**: if your design needs a worst case, take p95 and add
your own margin. SneezeLab will not pretend the cloud stops there.

## 2. Ventilation

Airborne concentration decays exponentially with air changes per hour:

```
remaining(t) = exp(-ACH * t / 3600)
```

| Label | ACH |
| --- | --- |
| `still` | 0.3 |
| `poor` | 1.0 |
| `normal` | 3.0 |
| `well_ventilated` | 6.0 |
| `outdoor` | 12.0 |

Multiply the airborne fraction by `remaining(t)`. A 3 ACH room keeps ~37% after 20
minutes, which is enough to make "open a window" a real mechanic. Since 0.3.0,
`summary["effective_airborne_after_10s"]` (and the Monte Carlo
`effective_airborne_after_10s_p50`) already include this dilution, and
`downwind_extent_p90_m` adds forward wind drift for outdoor scenes.

For a **deposition footprint** (where droplets land, e.g. splatter decals or
surface-contamination zones), use the ballistic fields instead of the cloud
extent: `ballistic_landing_p50_m` / `ballistic_landing_p90_m` overall, and
`landing_median_small_m` / `_mid_m` / `_large_m` with `fraction_landed_*` per
size class. Large droplets land close and fast; the cloud extent is mostly
carried air, not landed droplets.

## 3. Mask tradeoff

Masks cut range and increase sideways leakage. That asymmetry is a stealth mechanic:
a masked NPC contaminates less far ahead but more to the sides.

| Mask | Range x | Spread x | Leak |
| --- | --- | --- | --- |
| cloth | 0.55 | 1.8 | 0.25 |
| surgical | 0.45 | 1.6 | 0.15 |
| N95 | 0.30 | 1.4 | 0.05 |
| hand | 0.50 | 1.0 | 0.30 |
| elbow | 0.55 | 1.0 | 0.20 |

Read these as scenario multipliers, not filtration efficiencies. Do not display
"N95 = 95% protection" in your UI; it is not what the model says.

For a contamination zone that does not look suspiciously exact, drive the radius from
the ensemble instead of the point multiplier:

```python
from sneezelab import monte_carlo
from sneezelab.models import SneezeInput, Intervention

batch = monte_carlo(SneezeInput(seed=42, intervention=Intervention(mask="surgical")), n=1000)
batch.range_p90_m              # masked p90 with fit variability
batch.baseline_range_p90_m     # same ensemble, no mask
batch.range_reduction_ratio_p90
batch.mask_multiplier_p10, batch.mask_multiplier_p90
```

Once a mask is on, fit is the dominant uncertainty (`sensitivity["range_p90_m"]` puts
`mask_multiplier` first, above peak velocity). Let a fit diegetic "mask slipped" event
sample from `mask_multiplier_p90` for a beat of extra tension - and keep the label that
this is a scenario band, not measured filtration.

## 4. Humidity

Dry air keeps droplet nuclei airborne longer; humid air drops them sooner. Expose a
humidity slider and let players change strategy: dry room + poor ventilation is the
high-spread case, humid + well ventilated is the safe case. The engine-facing signal is
`gameplay.airborne_fraction_after_1s` and `..._after_10s`.

## 5. Bout

`double_sneeze_bout` is two independent puffs 1.2 s apart. Use the second puff's
particles to re-energise the first emitter if you want the visual of interacting clouds.
The physical interaction is a documented v1 simplification, not a solved problem.

## 6. Stealth: audible radius

```python
sound_radius_m = 2.0 + 0.55 * peak_velocity_ms
```

This is a **game heuristic**, not acoustics, and the export labels it that way
(`sound_radius_is_game_heuristic: true`). Use it for AI hearing checks, nothing else.

## 7. Animation

- **Head recoil:** invert the velocity curve. `recoil(t) = -timing.velocity_curve[t]`
  scaled to your rig; the snap lands on `peak_time_ms` (20 ms by default, which is
  faster than most blend trees expect - drive it with a curve, not a tween).
- **Eye closure:** begin 0-100 ms before the peak, hold through the peak, reopen over
  ~250 ms.
- **Torso compression:** 0-100 ms before peak, release on peak.
- **Audio envelope:** `audio.envelope_peak_ms` and `audio.envelope_duration_ms`;
  `audio.intensity_0_1` scales loudness for violent vs gentle presets.
- **Particles:** spawn `emission.droplet_count` over `timing.duration_ms`, cone
  `emission.droplet_cone_deg` (100 deg, far wider than the 15 deg airflow cone),
  median size `emission.droplet_size_median_um`.

## Preset cheat sheet

| Preset | Peak | Duration | Distribution | Scenario |
| --- | --- | --- | --- | --- |
| `gentle_sneeze` | 8 m/s | 300 ms | bimodal | NPC background |
| `normal_sneeze` | 15.9 m/s | 430 ms | han bimodal | default |
| `violent_allergy_indoor_dry` | 22 m/s | 500 ms | pareto | high-spread, survival |
| `suppressed_hand_sneeze` | 10 m/s | 350 ms | bimodal | stealth, close quarters |
| `masked_sneeze` | 12 m/s | 430 ms | han bimodal | hospital, pandemic |
| `outdoor_windy_sneeze` | 16 m/s | 430 ms | pareto | open world, 3 m/s wind |
| `child_sneeze` | 7 m/s | 300 ms | unimodal | labelled extrapolated |
| `double_sneeze_bout` | 15.9 m/s x2 | 430 ms x2 | han bimodal | comedy |

## Engine notes

- **Unity:** JSON drives a `ParticleSystem`; metres, +z forward, `+down` rotation for
  head angle.
- **Unreal:** Niagara hints in `engine.unreal`; keep at least 20 ms resolution near the
  peak when resampling the velocity curve.
- **Godot:** `engine.godot.suggested_process_material` maps to `GPUParticles3D`.
- No engine SDK is required in v1. JSON only.
