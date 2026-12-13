# SneezeLab — Saving the World with each Sneeze.

**The open, validated mechanics of a sneeze — trigger to puff.**
By Tanaka Zinyengere, Snashco LLC · Part of SnoozeAI

> **Disclaimer.** SneezeLab is a research and education tool. It is not a medical device. It does not diagnose, treat, or predict disease. It does not determine whether a sneeze is infectious. Scenario outputs are estimates under stated assumptions, not predictions for a specific person. Consult a qualified health professional for medical advice.

> **You can use this repo.**
> We advise you to use it to save the world, and to bring deeper solutions — safer classrooms, healthier hospitals, better ventilation, more believable games, better science education.
>
> **Hard block:** Do NOT use SneezeLab for any nefarious activities — including bioweapons, pathogen-spread optimisation, surveillance, harassment, or deception. See `LICENSE-ETHICAL-USE.md`. Violation terminates your license.
>
> **Saving the World with each Sneeze.**
> — Tanaka Zinyengere, Snashco LLC

**Open for good-faith use, closed for nefarious use.** This is source-available with ethical restrictions plus a commercial dual-license, not pure OSI open source. See `docs/LICENSING.md`.

## What it is

A modular, probabilistic, reproducible Python toolkit that models a sneeze as five stages:

```
TRIGGER → AIRFLOW → DROPLETS → PUFF / CLOUD → EVAPORATION + FALLOUT
```

Every output is a distribution (p10 / p50 / p90 / p95), never a single "a sneeze goes X metres" number. Every default parameter cites a published paper.

It is **not** an app, a detector, a diagnosis tool, a CFD solver, or a neural model. It is the physics engine that games, VFX tools, classroom demos and research notebooks build on.

## Install

```bash
git clone https://github.com/tanakazinyengere/SneezeLab
cd SneezeLab
pip install -e .
```

## Quickstart

```python
from sneezelab import simulate, monte_carlo, SneezeInput

result = simulate(preset="normal_sneeze", seed=42)
print(result.summary)                       # range_p50_m, range_p90_m, airborne_after_10s ...

batch = monte_carlo(SneezeInput(seed=42), n=1000)
print(batch.range_p10_m, batch.range_p50_m, batch.range_p90_m, batch.range_p95_m)
print(batch.sensitivity["range_p90_m"])     # which sampled driver moves the range
```

Each Monte Carlo realisation is one coherent sneeze: peak velocity, duration and peak
time are drawn, the velocity curve is integrated to an implied exhaled volume, and that
volume drives the puff. With a mask on, the fit multiplier is sampled too, so the batch
reports both the masked band and the unmasked baseline of the same ensemble.

CLI:

```bash
sneezelab validate --verbose
sneezelab run --preset normal_sneeze --seed 42 --output result.json
```

## Validate the claims

```bash
sneezelab validate --verbose      # 31 checks: pass / fail / warn
```

Every check compares the shipping code against a published value or a hard invariant,
and any `fail` exits non-zero. What passes, what is only qualitative, and the one
documented deviation from the build spec are in `docs/VALIDATION.md`.

## Demo

```bash
pip install -e ".[demo]"
python -m sneezelab.demo          # or: streamlit run sneezelab/demo/app.py
```

Sliders for peak velocity, duration, humidity, temperature, mask, head angle and
droplet distribution; charts for the velocity curve, puff path, range percentiles and
airborne fraction; a one-click Unity JSON download.

## Docs

- `docs/ARCHITECTURE.md` - module map and design rules
- `docs/PARAMETERS.md` - all 103 parameters with sources (generated from the YAML)
- `docs/VALIDATION.md` - what passes, what is extrapolated, what is a placeholder
- `docs/GAMES.md` - contamination zone, ventilation, mask tradeoff, humidity, bout,
  stealth and animation recipes
- `docs/LICENSING.md` - plain-English licensing

## Game example (Unity)

```python
from sneezelab import simulate, export_unity

result = simulate(preset="violent_allergy_indoor_dry")
export_unity(result, "Assets/SneezePresets/violent_allergy.json")
```

The JSON drives particle spawn, animation timing, audio envelope and a contamination zone. Credits and the ethical-use notice are embedded and cannot be stripped. See `docs/GAMES.md`.

## What it cannot do

- Predict whether a specific person sneezes at a specific time
- Tell whether a sneeze is infectious, allergic, or just dust
- Diagnose anything from sneeze count or sound
- Give a universal "safe distance"

## Licensing summary

| Layer | License | File |
| --- | --- | --- |
| Code | Apache-2.0 | `LICENSE-CODE` |
| Parameter data | CC-BY-4.0 | `LICENSE-DATA` |
| Docs, presets, notebooks | CC-BY-4.0 | `LICENSE-DOCS` |
| Ethical use (all layers) | SneezeLab Ethical Use Addendum | `LICENSE-ETHICAL-USE.md` |
| Names, logos, motto | All rights reserved | `TRADEMARK.md` |
| Closed / no-credit use | Commercial licence from Snashco LLC | `COMMERCIAL-LICENSE.md` |

## How to cite

Zinyengere, T. & Snashco LLC (2026). *SneezeLab: Open-Source Sneeze Mechanics Model.* https://github.com/tanakazinyengere/SneezeLab — see `CITATION.cff`. Also cite the original papers listed in `docs/PARAMETERS.md`.

## Contributing

See `CONTRIBUTING.md`. Copyright (c) 2026 Tanaka Zinyengere and Snashco LLC.
