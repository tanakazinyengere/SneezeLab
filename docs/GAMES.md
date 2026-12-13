# SneezeLab for Games

*Saving the World with each Sneeze.* Copyright (c) 2026 Tanaka Zinyengere and Snashco LLC

> SneezeLab is a research and education tool, not a medical device. Game outputs are scenario estimates, not predictions for a specific person.

## 10-line integration

```python
from sneezelab import simulate, export_unity
result = simulate(preset="violent_allergy_indoor_dry")
export_unity(result, "Assets/SneezePresets/violent_allergy.json")
```

Load the JSON in Unity, Unreal (Niagara hints) or Godot (GPUParticles3D hints). No engine SDK is needed. Keep the `credits` block in the file.

## Presets

| Preset | Peak | Duration | Use |
| --- | --- | --- | --- |
| `gentle_sneeze` | 8 m/s | 300 ms | Background NPC |
| `normal_sneeze` | 15.9 m/s | 430 ms | Default |
| `violent_allergy_indoor_dry` | 22 m/s | 500 ms | Survival / plague, high spread |
| `suppressed_hand_sneeze` | 10 m/s | 350 ms | Stealth, close quarters |
| `masked_sneeze` | 12 m/s | 430 ms | Hospital / pandemic sim |
| `outdoor_windy_sneeze` | 16 m/s | 430 ms | Open world |
| `child_sneeze` | 7 m/s | 300 ms | Extrapolated, not validated on children |
| `double_sneeze_bout` | 15.9 m/s × 2 | 430 ms × 2, 1.2 s gap | Comedy / animation |

## Mechanics you can build

1. **Contamination zone.** Draw `max_extent_p50_m` as the visible radius and `max_extent_p90_m` as the gameplay danger radius. Remember `zmax` is a lower bound, so keep a small random overshoot.
2. **Ventilation.** Airborne fraction decays with `exp(−ACH · t / 3600)`. Open windows and fans change the number of air changes per hour.
3. **Masks.** A mask cuts range but widens sideways leakage. Good for stealth and risk/reward. These are scenario multipliers, not filtration percentages. Don't tell players "N95 = 95 % safe".
4. **Humidity.** Dry air keeps small droplets airborne longer (more than 4× nuclei in the reference study); humid air drops them faster. Let players change humidity to change tactics.
5. **Bouts.** v1 models a double sneeze as two independent puffs 1.2 s apart. Real puffs interact; that is a v2 item.
6. **Stealth.** `sound_radius_m` is a game heuristic derived from peak velocity. It is not physics.
7. **Animation.** The velocity curve is front-loaded: peak at about 20 ms, total about 430 ms. Drive head recoil with the inverted curve, eye closure at peak, torso compression in the 100 ms before it.
8. **Procedural variety.** Use `monte_carlo` samples so no two sneezes are identical.

## Rules

- Do not present contamination radii as real-world safe distances.
- Do not use SneezeLab outputs for health claims in a product.
- Closed-source, no-credit use needs a commercial licence (`COMMERCIAL-LICENSE.md`). Otherwise credit SneezeLab and Tanaka Zinyengere / Snashco LLC.
- Nefarious use is prohibited (`LICENSE-ETHICAL-USE.md`).
