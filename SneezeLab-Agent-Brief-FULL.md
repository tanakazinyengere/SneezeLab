# AGENT BRIEF — SneezeLab: Open-Source Sneeze Mechanics Model
## Build Spec + Licensing Spec — For Agent Implementation

> **READ THIS ENTIRE FILE BEFORE WRITING ANY CODE.**
> Your job is to build a working, validated, open-source sneeze mechanics model in Python.
> Do NOT invent physics. Do NOT invent parameters. Every parameter below comes from published research cited in Section 13.
> If a value is uncertain, encode it as a distribution / range, never as a single magic number.
> If a feature is not in this spec, do NOT build it in v1.
> If a licensing file is specified in Section 2, create it EXACTLY as specified. Do not substitute MIT-only.

---

## 0. Project Identity — Use Exactly

- **Project name:** SneezeLab
- **Parent brand:** SnoozeAI
- **Legal owner / copyright holder:** Tanaka Zinyengere, Snashco LLC
- **Repo name:** `SneezeLabs`
- **Package name:** `sneezelab`
- **Motto (must appear in README, docs, demo, CLI help, export JSON):** `Saving the World with each Sneeze.`
- **Tagline:** The open, validated mechanics of a sneeze — trigger to puff.
- **What it is:** A modular, probabilistic, reproducible toolkit that models a sneeze from trigger → airflow → droplet formation → cloud transport → evaporation → fallout.
- **What it is NOT:**
  - Not a medical device
  - Not a diagnostic tool
  - Not a predictor of whether a specific person will sneeze at a specific time
  - Not a predictor of viral load, infection, allergy, COVID, flu, or any disease
  - Not a universal "safe distance" calculator
  - Not a CFD replacement. CFD is an optional research backend in v2+, not v1.
  - **Not a neural AI model. Not a fine-tune of Llama / Qwen / Gemma / any base model.** See Section 2.1 — this is critical for licensing.

### 0.1 Non-Negotiable Principles

1. **Distributions, not point estimates.** Every output that varies in real life must return mean, median, p10, p50, p90, p95, and full samples when requested.
2. **Cite the parameter.** Every default parameter must have: `value`, `unit`, `source`, `source_doi_or_url`, `population`, `n`, `method`, `uncertainty`, `valid_range`, `last_reviewed`.
3. **Method matters.** Air velocity ≠ droplet velocity ≠ visible plume-front velocity. Never conflate them. Label every velocity.
4. **Fail loudly on extrapolation.** If inputs are outside validated ranges, warn + clamp + log, do not silently extrapolate.
5. **Deterministic when seeded.** Same seed + same inputs = same outputs. Always.
6. **No audio upload by default.** v1 is mechanics only. No microphone, no cloud, no user data collection.
7. **No health claims.** README, docs, CLI help, and demo must all carry the disclaimer in Section 12.
8. **Credits are not optional.** Every file, export, and demo must carry credits to Tanaka Zinyengere and Snashco LLC per Section 2. Do not strip credits in exports.
9. **Ethical use is enforced in license, not just README.** See Section 2.4.

---

## 1. Target Users

| User | What they need |
| --- | --- |
| Game developer (Unity / Unreal / Godot) | Fast, tunable sneeze presets: velocity curve, cone, droplet count, range, fallout — at 60fps, no CFD |
| VFX / technical artist | Exportable particle parameters, timing curves, puff growth curves |
| Researcher / student | Reproducible parameter library, validation notebooks, citable defaults |
| Ventilation / indoor-air engineer | Scenario comparison: humidity, mask, head angle, room volume, ventilation |
| Educator | Interactive demo showing why "sneeze goes X metres" is wrong |

---

## 2. LICENSING — READ CAREFULLY, IMPLEMENT EXACTLY

### 2.1 What SneezeLab Actually Is (Licensing Classification)

This is the question DeepSeek asked — and the answer determines everything:

**SneezeLab is trained / built ENTIRELY FROM SCRATCH. It is NOT fine-tuned from Llama, Qwen, Gemma, or any other base model.**

There are NO neural weights in v1. There is NO base-model license to inherit. There is NO Llama Community License, Qwen License, or Gemma Terms to comply with.

What SneezeLab actually contains:
1. **Code** — Python: airflow curves, droplet sampling, Bourouiba puff math, evaporation, fallout, Monte Carlo, CLI, exports
2. **Parameter Data** — Compiled numeric values from published papers (e.g. peak velocity 15.9 m/s, duration 430 ms, droplet distributions), each with source attribution
3. **Docs / Presets / Notebooks** — Explanations, game presets, validation notebooks
4. **Brand / Trademark** — SneezeLab, SnoozeAI, Snashco LLC names, logos, motto

Because of that, a single MIT file is **WRONG** for this project:
- MIT was made for code, not for data / parameters
- MIT allows anyone to clone, rebrand, close-source, and sell it with almost no protection
- MIT has no patent grant, no trademark protection, and no ethical-use restriction
- MIT does NOT stop cloning — it explicitly permits it

**Therefore: Do NOT use MIT-only. Use the layered structure in 2.2.**

### 2.2 Licensing Structure — Use This Exact Split

| Layer | What it covers | License to use | File |
| --- | --- | --- | --- |
| **Code** | All `.py` files, CLI, simulation, export code | **Apache-2.0** | `LICENSE-CODE` |
| **Parameter Data + Datasets** | All `.yaml` / `.json` / `.csv` in `parameters/` | **CC-BY-4.0** | `LICENSE-DATA` |
| **Docs, Presets, Notebooks, Examples** | `docs/`, `notebooks/`, `examples/`, game presets | **CC-BY-4.0** | `LICENSE-DOCS` (can be same text as LICENSE-DATA, separate file for clarity) |
| **Ethical Use / Anti-Nefarious** | Applies to ALL layers — code + data + docs | **SneezeLab Ethical Use Addendum** | `LICENSE-ETHICAL-USE.md` — see 2.4 |
| **Trademark** | Names, logos, motto | **All Rights Reserved — Trademark Notice** | `TRADEMARK.md` — see 2.5 |
| **Commercial / Closed Use** | Anyone who wants to use it WITHOUT the ethical + attribution + share-alike conditions | **Commercial License — Contact Snashco LLC** | `COMMERCIAL-LICENSE.md` — see 2.6 |

**Why Apache-2.0 for code, not MIT:**
- Apache-2.0 requires preservation of copyright + license notices (stronger credit protection than MIT in practice)
- Apache-2.0 includes an explicit patent grant + patent retaliation clause — if someone sues over patents, they lose their license
- Apache-2.0 requires stating changes when you modify files — makes stealth cloning / rebranding harder
- Apache-2.0 is still OSI-approved open source, so researchers / game studios will trust and use it, unlike a custom "do not clone" license that scares everyone off

**Why CC-BY-4.0 for data/docs:**
- CC-BY-4.0 is designed for data, not code
- Requires attribution to Tanaka Zinyengere and Snashco LLC
- Allows reuse / remix, but credit must travel with the data
- Matches how research parameters should be cited

**Why NOT GPL for v1:**
GPL would be the strongest anti-clone weapon (forces derivatives to stay open), but it scares game studios — many will not touch GPL code in a commercial game. Apache-2.0 + Trademark + Ethical Addendum is the balance: open enough to get adopted, protected enough that cloning without credit is a license violation, not just rude.

> Agent note: If the owner later decides they want maximum anti-clone protection even at the cost of game-studio adoption, the upgrade path is: Code → **GPLv3** or **AGPLv3** (for hosted/demo use). Do NOT make that change without owner confirmation. Ship v1 as Apache-2.0 per this spec.

### 2.3 Copyright + Credits — Exact Text To Use Everywhere

**Copyright line (use in EVERY license file, EVERY source file header, EVERY export):**

```
Copyright (c) 2026 Tanaka Zinyengere and Snashco LLC
SneezeLab — Saving the World with each Sneeze.
```

**Source file header — add to TOP of every `.py` file:**

```python
# SneezeLab — Saving the World with each Sneeze.
# Copyright (c) 2026 Tanaka Zinyengere and Snashco LLC
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License and the
# SneezeLab Ethical Use Addendum. See LICENSE-CODE and LICENSE-ETHICAL-USE.md.
# Original work by Tanaka Zinyengere, Snashco LLC — https://github.com/tanakazinyengere/SneezeLabs
```

**Parameter YAML header — add to TOP of every `.yaml` in `parameters/`:**

```yaml
# SneezeLab Parameter Data
# Copyright (c) 2026 Tanaka Zinyengere and Snashco LLC
# Licensed under CC-BY-4.0. Attribution required. See LICENSE-DATA.
# Original compilation by Tanaka Zinyengere, Snashco LLC.
# Each parameter below cites its original scientific source — cite both.
```

**Export JSON — every export MUST include this block (do not allow stripping):**

```json
{
  "credits": {
    "project": "SneezeLab",
    "motto": "Saving the World with each Sneeze.",
    "authors": ["Tanaka Zinyengere"],
    "copyright_holder": "Tanaka Zinyengere and Snashco LLC",
    "copyright": "Copyright (c) 2026 Tanaka Zinyengere and Snashco LLC",
    "code_license": "Apache-2.0",
    "data_license": "CC-BY-4.0",
    "ethical_use": "See LICENSE-ETHICAL-USE.md — nefarious use is prohibited",
    "repository": "https://github.com/tanakazinyengere/SneezeLabs",
    "citation": "Zinyengere, T. & Snashco LLC (2026). SneezeLab: Open-Source Sneeze Mechanics Model. https://github.com/tanakazinyengere/SneezeLabs"
  }
}
```

**CITATION.cff — create this file:**

```yaml
cff-version: 1.2.0
message: "If you use this software, please cite it as below."
authors:
  - family-names: "Zinyengere"
    given-names: "Tanaka"
    affiliation: "Snashco LLC"
    orcid: ""
title: "SneezeLab: Open-Source Sneeze Mechanics Model"
version: 0.1.0
doi: ""
date-released: 2026-12-12
url: "https://github.com/tanakazinyengere/SneezeLabs"
license: Apache-2.0
abstract: "SneezeLab is an open, validated mechanics model of a sneeze — from trigger to puff. Saving the World with each Sneeze."
keywords:
  - sneeze
  - fluid-mechanics
  - droplet
  - puff
  - game-development
  - public-health
```

### 2.4 SneezeLab Ethical Use Addendum — HARD BLOCK ON NEFARIOUS USE

**Create file: `LICENSE-ETHICAL-USE.md` with EXACTLY this content (do not soften it):**

```markdown
# SneezeLab Ethical Use Addendum
## Binding on all use of SneezeLab Code, Data, Docs, and Presets

SneezeLab is released to help the world.
**Motto: Saving the World with each Sneeze.**

You MAY use SneezeLab to:
- Build games, VFX, education, research, ventilation, and public-health tools
- Build deeper solutions that make indoor air safer, classrooms healthier, hospitals safer, and games more believable
- Learn, teach, publish research, and improve the model — with credit

You are ADVISED and ENCOURAGED to use SneezeLab to save the world and to bring deeper solutions.
If you build with SneezeLab, build something that helps people breathe safer, learn better, or play better.

You MUST NOT use SneezeLab — in whole or in part, directly or indirectly — for any nefarious activity, including but not limited to:

1. **Bioweapons / Bioterrorism** — Designing, optimising, modelling, or facilitating the spread of pathogens, toxins, or biological weapons via sneezing, coughing, aerosols, or airborne transmission.
2. **Harmful pathogen work** — Modelling how to increase infectivity, range, persistence, or lethality of any pathogen.
3. **Surveillance / Targeting** — Using sneeze detection, identification, or tracking to surveil, profile, target, or harm individuals.
4. **Harassment / Intimidation** — Using sneeze mechanics to harass, shame, dox, or intimidate any person.
5. **Deception / Misinformation** — Creating fake medical claims, fake "safe distance" guarantees, or fake diagnostic claims using SneezeLab outputs.
6. **Weapons / Military harm** — Any use intended to cause physical harm via airborne spread.
7. **Circumvention** — Removing, hiding, or stripping credits, disclaimers, or this Addendum to hide origin or evade these restrictions.

**This is a HARD BLOCK, not a suggestion.**

Violation of this Addendum automatically terminates your license to use SneezeLab.
Snashco LLC reserves the right to revoke access, request takedown, and pursue legal remedies.

If you are unsure whether your use is allowed, contact Snashco LLC BEFORE you build it.

---
Copyright (c) 2026 Tanaka Zinyengere and Snashco LLC. All rights reserved as to trademark and this Addendum.
Saving the World with each Sneeze.
```

**Enforcement in code — agent MUST implement:**
- `sneezelab/__init__.py` must print / log the motto + ethical notice on first import in verbose mode (not on every import silently).
- CLI `--help` must show: motto + ethical use line + "Nefarious use prohibited. See LICENSE-ETHICAL-USE.md"
- Demo footer must show motto + ethical use + credits + disclaimer.
- Export JSON must include `ethical_use` field from 2.3 — never allow export without it. Add a test `test_export_includes_credits_and_ethical_notice` that fails if stripped.
- README top must include the Ethical Use section (see Section 12.2).

**Legal honesty note for agent / owner (put in `docs/LICENSING.md`, do NOT hide):**
An ethical-use addendum is NOT OSI-approved open source in the strict sense. That is intentional. SneezeLab is "source-available with ethical restrictions + commercial dual-license" — not pure MIT open source. Be honest about that in README: "Open for good-faith use, closed for nefarious use." This is the same pattern used by many responsible AI / bio projects. It will deter some purists, but it is the only way to have both openness AND a hard block on bioweapon / harm use.

### 2.5 Trademark — Anti-Rebrand Protection

**Create file: `TRADEMARK.md`:**

```markdown
# SneezeLab Trademark Notice

SneezeLab, SnoozeAI, Snashco LLC, and the motto "Saving the World with each Sneeze."
are trademarks / brand identifiers of Tanaka Zinyengere and Snashco LLC. All rights reserved.

You MAY:
- Say "Built with SneezeLab" / "Powered by SneezeLab" with credit
- Link to the original repo
- Fork the code for good-faith use under its licenses

You MUST NOT:
- Rebrand a copy of SneezeLab as your own original project without credit
- Use SneezeLab / SnoozeAI / Snashco LLC names, logos, or motto to imply endorsement
- Register a confusingly similar name, domain, or trademark
- Remove credits from code, data, docs, or exports

Forks must be clearly labelled as forks, e.g. "Fork of SneezeLab by Tanaka Zinyengere / Snashco LLC"
and must retain all credits and this notice.
```

**Agent tasks:**
- Add a `trademark_check` to validation: every export / README / demo must contain "SneezeLab" + "Snashco LLC" + motto. Fail CI if missing.
- Do NOT ship a logo in v1 unless owner provides one. Use text-only wordmark: `SneezeLab` in docs.

### 2.6 Commercial License — For Closed / Proprietary Use

**Create file: `COMMERCIAL-LICENSE.md`:**

```markdown
# SneezeLab Commercial License

If you want to use SneezeLab WITHOUT the attribution, ethical-use, or
share requirements in the open licenses — for example:
- Closed-source commercial game with no credits
- Proprietary ventilation / health product with no attribution
- Private internal use where you cannot disclose SneezeLab usage

...you need a Commercial License from Snashco LLC.

Contact: Snashco LLC — via https://github.com/tanakazinyengere/SneezeLabs
Subject: SneezeLab Commercial License Request

Commercial licenses are granted at Snashco LLC's sole discretion.
Nefarious use is NEVER licensed, commercially or otherwise.

Saving the World with each Sneeze.
Copyright (c) 2026 Tanaka Zinyengere and Snashco LLC.
```

### 2.7 Files To Create For Licensing (Checklist)

- [ ] `LICENSE-CODE` — Full Apache-2.0 text, with copyright line: `Copyright (c) 2026 Tanaka Zinyengere and Snashco LLC`
- [ ] `LICENSE-DATA` — Full CC-BY-4.0 text, with attribution requirement to Tanaka Zinyengere and Snashco LLC
- [ ] `LICENSE-DOCS` — Full CC-BY-4.0 text (can duplicate LICENSE-DATA, separate file)
- [ ] `LICENSE-ETHICAL-USE.md` — Exact text from 2.4
- [ ] `TRADEMARK.md` — Exact text from 2.5
- [ ] `COMMERCIAL-LICENSE.md` — Exact text from 2.6
- [ ] `NOTICE` — Apache NOTICE file: copyright + "This product includes SneezeLab parameter data compiled from published research. See PARAMETERS.md for original sources."
- [ ] `docs/LICENSING.md` — Plain-English explainer: what is Apache vs CC-BY vs Ethical Addendum, what you can / cannot do, how to give credit, how to get commercial license, why not MIT-only, why no base-model inheritance
- [ ] `CITATION.cff` — Exact text from 2.3
- [ ] `README.md` — Must have Licensing + Ethical Use + Credits sections at top (see Section 12.2)
- [ ] Source headers — Every `.py` file, every parameter YAML (see 2.3)
- [ ] Export credits — Every export JSON/CSV (see 2.3)

**Agent MUST NOT:**
- Create only a single `LICENSE` file with MIT and call it done
- Copy GPL code from OpenFOAM / Basilisk / Holzmann into this repo
- Redistribute VocalSound / AudioSet raw audio unless license allows
- Remove or weaken the Ethical Use Addendum
- Claim SneezeLab is MIT-only, OSI-pure, or public domain

---

## 3. Architecture — Three Layers, One Interface

```
sneezelab/
  __init__.py
  config.py
  parameters/
    __init__.py
    registry.py
    data/
      airflow.yaml
      droplets.yaml
      puff.yaml
      reflex.yaml
      baseline.yaml
  reflex/
    __init__.py
    triggers.py
    bout.py
  airflow/
    __init__.py
    velocity.py
    geometry.py
  droplets/
    __init__.py
    distributions.py
    formation.py
  puff/
    __init__.py
    bourouiba.py
    evaporation.py
    fallout.py
    room.py
  scenarios/
    __init__.py
    presets.py
    masks.py
    environments.py
  simulation/
    __init__.py
    sneeze.py
    monte_carlo.py
    results.py
  export/
    __init__.py
    json_export.py
    csv_export.py
    unity_export.py
    unreal_export.py
    godot_export.py
  validation/
    __init__.py
    checks.py
    fixtures.py
  cli/
    __init__.py
    main.py
  demo/
    app.py
tests/
  test_reflex.py
  test_airflow.py
  test_droplets.py
  test_puff.py
  test_validation.py
  test_export.py
  test_reproducibility.py
  test_licensing.py
docs/
  README.md
  ARCHITECTURE.md
  PARAMETERS.md
  VALIDATION.md
  GAMES.md
  LICENSING.md
  CONTRIBUTING.md
notebooks/
  01_validation_airflow.ipynb
  02_validation_droplets.ipynb
  03_validation_puff.ipynb
  04_humidity_effect.ipynb
  05_mask_and_head_angle.ipynb
  06_game_presets.ipynb
examples/
  basic_sneeze.py
  monte_carlo_sneeze.py
  game_preset_export.py
  room_scenario.py
```

### 3.1 Module Responsibilities

- `parameters/`: Single source of truth. No hardcoded physics constants anywhere else. All modules import from registry.
- `reflex/`: Probability of sneeze, bout size, inter-sneeze interval. Probabilistic only.
- `airflow/`: Velocity-time curve, spread angles, mouth/nose geometry.
- `droplets/`: Size distributions, velocity distributions, initial positions.
- `puff/`: Cloud centre, radius, entrainment, evaporation, fallout, deposition.
- `scenarios/`: Named presets, masks, environments.
- `simulation/`: Orchestrates one sneeze + Monte Carlo batch.
- `export/`: Game-engine-ready JSON/CSV. No engine SDK dependency in v1. Must always include credits + ethical notice.
- `validation/`: Automated checks against published values. Must pass in CI.
- `cli/`: `sneezelab run`, `sneezelab monte-carlo`, `sneezelab validate`, `sneezelab export`.
- `demo/`: Streamlit or Gradio web demo. Sliders in, distributions out.

---

## 4. Core Data Models

Use Pydantic v2 for all inputs/outputs. Every model must have `.model_dump()` and JSON schema.

### 4.1 SneezeInput

```python
class PersonProfile(BaseModel):
    age_years: float | None = None
    height_m: float | None = None
    mouth_width_m: float = 0.043  # mean of Han male/female mouth widths, see params
    exhaled_volume_L: float = 1.0  # 0.5 to 1.5 valid range
    sensitivity: float = 0.5  # 0.0 low to 1.0 high, reflex layer only
    has_allergy: bool | None = None
    has_respiratory_condition: bool | None = None
    notes: str = ""

class Trigger(BaseModel):
    type: Literal["dust","pollen","smoke","capsaicin","cold_air","bright_light","allergen","infection","unknown","custom"]
    intensity: float = 0.5  # 0.0 to 1.0
    duration_s: float = 1.0
    label: str = ""

class Environment(BaseModel):
    temperature_C: float = 20.0  # valid 15 to 30
    relative_humidity_pct: float = 45.0  # valid 10 to 90
    humidity_label: Literal["dry","normal","humid"] | None = None
    wind_speed_ms: float = 0.0  # 0 indoor, up to 5 outdoor in v1
    wind_direction_deg: float = 0.0
    room_volume_m3: float | None = None
    air_changes_per_hour: float | None = None
    ventilation_label: Literal["still","poor","normal","well_ventilated","outdoor"] = "normal"

class Intervention(BaseModel):
    mask: Literal["none","cloth","surgical","n95","hand","elbow"] = "none"
    head_angle_deg: float = 0.0  # 0 = straight ahead, positive = down
    head_bent: bool = False
    tissue: bool = False

class SneezeInput(BaseModel):
    person: PersonProfile = PersonProfile()
    trigger: Trigger | None = None
    environment: Environment = Environment()
    intervention: Intervention = Intervention()
    peak_velocity_ms: float | None = None  # if None, sample from distribution
    duration_ms: float | None = None  # if None, sample
    droplet_distribution: Literal["lognormal_unimodal","lognormal_bimodal","pareto","han_bimodal"] = "han_bimodal"
    seed: int | None = None
    n_droplets: int = 10000  # for Monte Carlo droplet sampling, cap 100000
    n_samples: int = 1000  # for Monte Carlo sneeze-level sampling
```

### 4.2 SneezeResult

```python
class VelocityCurve(BaseModel):
    t_ms: list[float]
    velocity_ms: list[float]
    peak_velocity_ms: float
    peak_time_ms: float
    duration_ms: float

class DropletStats(BaseModel):
    n_droplets: int
    diameter_median_um: float
    diameter_p10_um: float
    diameter_p90_um: float
    diameter_mean_um: float
    fraction_small_lt_5um: float  # stays airborne
    fraction_mid_5_to_100um: float
    fraction_large_gt_100um: float  # ballistic fallout
    velocity_mean_ms: float
    velocity_p90_ms: float
    velocity_max_ms: float

class PuffTrajectory(BaseModel):
    t_s: list[float]
    centre_m: list[float]
    radius_m: list[float]
    max_extent_m: list[float]
    airborne_fraction: list[float]
    deposited_fraction: list[float]

class SneezeResult(BaseModel):
    input: SneezeInput
    velocity_curve: VelocityCurve
    droplets: DropletStats
    puff: PuffTrajectory
    summary: dict  # range_p50_m, range_p90_m, range_p95_m, airborne_after_1s, airborne_after_10s, etc.
    warnings: list[str]
    parameter_versions: dict[str, str]
    seed_used: int
    model_version: str = "0.1.0"
    credits: dict  # MUST be present, see Section 2.3
```

### 4.3 Parameter Entry Schema

Every parameter in YAML must follow this shape:

```yaml
peak_velocity:
  value: 15.9
  unit: "m/s"
  distribution: "gamma"
  distribution_params:
    shape: 3.2
    scale: 5.0
  range_min: 9.88
  range_max: 23.5
  population: "10 healthy young adults, 5 male / 5 female"
  n: 10
  method: "High-frequency PIV at 2986 Hz"
  source: "Han et al. 2021, Building and Environment"
  source_url: "https://pmc.ncbi.nlm.nih.gov/articles/PMC8663001/"
  valid_range: [5.0, 30.0]
  warning_outside_valid: "Peak velocity outside validated PIV range. Result is extrapolation."
  version: "1.0"
  last_reviewed: "2026-12-12"
```

---

## 5. Layer 1 — Reflex / Trigger Model

### 5.1 What To Build

- `reflex/triggers.py`:
  - `trigger_probability(trigger, person, environment) -> float 0..1`
  - Must be monotonic in intensity and sensitivity.
  - Must NOT claim certainty. Max probability capped at 0.95.
  - Default mapping (document as heuristic, NOT clinical):
    - dust 0.35, pollen 0.45, smoke 0.55, capsaicin 0.80, cold_air 0.25, bright_light 0.20 (photic), allergen 0.60, infection 0.50, unknown 0.15
    - Multiply by sensitivity factor: `0.5 + sensitivity`
    - Clamp 0.02 to 0.95
- `reflex/bout.py`:
  - `sample_bout_size(p_single, rng) -> int`
  - Bout size distribution: 1 = 55%, 2 = 30%, 3 = 10%, 4+ = 5% (label as placeholder prior, needs validation data, do NOT present as published fact)
  - `sample_inter_sneeze_interval_s(rng) -> float` — lognormal, median 1.2s, sigma 0.5, range 0.3 to 5.0s, label as placeholder prior

### 5.2 What NOT To Build In v1

- No diagnosis
- No allergy vs infection classifier
- No photic sneeze gene model
- No medication model beyond a documented `sensitivity` modifier

---

## 6. Layer 2 — Airflow Model

### 6.1 Default Parameters (Han et al. 2021, PIV)

| Parameter | Default | Range | Notes |
| --- | --- | --- | --- |
| Sneeze duration time (SDT) | 430 ms | 123–828 ms | Ensemble average |
| Peak velocity time (PVT) | 20 ms | 5–50 ms | Peak in first 20ms |
| Peak velocity (PV) | 15.9 m/s | 9.88–23.5 m/s | Ensemble average, max instantaneous |
| Temporal shape | Gamma distribution | — | Velocity-time curve follows gamma shape |
| Vertical spread angle | 15.1° | 10–20° | Narrow cone |
| Horizontal spread angle | 15.4° | 10–20° | Narrow cone |
| Mouth width male | 4.7 cm | — | Han sample |
| Mouth width female | 3.9 cm | — | Han sample |
| Mouth width default | 4.3 cm | — | Mean of above |
| Sample | 10 healthy young adults | — | 5M / 5F, avg age ~29 |
| Room temp in study | 24°C | — | |
| Room humidity in study | 40–45% | — | |

### 6.2 Functions To Implement

- `airflow/velocity.py`:
  - `gamma_velocity_curve(t_ms, peak_velocity, peak_time, duration) -> velocity`
  - Must peak at `peak_time`, decay to ~0 at `duration`
  - Must integrate to a plausible exhaled volume check: warn if implied volume is outside 0.3–2.0 L
  - `sample_peak_velocity(rng) -> float` — sample from gamma / truncated normal fitted to 9.88–23.5 range, mean 15.9
  - `sample_duration(rng) -> float` — sample from lognormal, median 430ms, range 123–828ms
  - `sample_spread_angles(rng) -> (vertical_deg, horizontal_deg)`
- `airflow/geometry.py`:
  - `mouth_area_m2(mouth_width_m) -> float` — ellipse approximation, document assumption
  - `initial_cone(origin, direction, vertical_angle, horizontal_angle) -> Cone`
  - `head_direction(head_angle_deg) -> vector` — 0° = forward, +down

### 6.3 Validation For Airflow

- Peak must occur within 5–50ms
- Duration must be 123–828ms for sampled values
- Velocity curve must be non-negative, start near 0, end near 0
- Gamma shape must match Han qualitative shape: fast rise, slower decay

---

## 7. Layer 3 — Droplets Model

### 7.1 Distributions To Support (All Four)

**A. `lognormal_unimodal` — Han unimodal**
- Geometric mean: 360.1 µm
- Geometric SD: 1.5

**B. `lognormal_bimodal` — Han bimodal, DEFAULT**
- Overall geometric mean: 74.4 µm, GSD 1.7
- Peak 1: GM 386.2 µm, GSD 1.8
- Peak 2: GM 72.0 µm, GSD 1.5
- Mixture weight: 0.5 / 0.5 default, expose as parameter, document as fitted not published

**C. `pareto` — Liu / Bourouiba style**
- Ne(D) = B / D², B = 0.061 m
- Diameter range: 1 to 1000 µm
- Ejected volume: 13.2 µL for 1L exhalation at 20 m/s, 61,650 droplets (Liu et al.)
- Use for puff-layer compatibility

**D. `han_bimodal` — Alias for B, but with Han's exact bimodal equations from Holzmann case**
- Must match Holzmann's OpenFOAM case distribution when same seed used

### 7.2 Droplet Velocity

- `droplets/distributions.py`:
  - `sample_diameters(n, distribution, rng) -> array µm`
  - `sample_droplet_velocities(n, air_velocity_curve, rng) -> array m/s`
  - Droplet velocity rules:
    - Mean droplet velocity: 2.0–5.4 m/s across subjects (particle tracking velocimetry, 35 sneezes, 4 subjects)
    - <10% of droplets > 8 m/s
    - Average max droplet velocity: 16.5 m/s
    - Average droplet spread angle: 100° (droplets spread wider than airflow cone — do NOT confuse with 15° airflow cone)
  - Small droplets (<5 µm) follow air closely. Large droplets (>100 µm) are ballistic + gravity dominated.
- `droplets/formation.py`:
  - v1: Placeholder that documents the cough-machine physics without running CFD.
  - Must include: sheet → ligament → droplet breakup description, Dimotakis velocity formula, Weber / Reynolds definitions.
  - Must NOT claim to simulate breakup in v1. Label as `formation_model = "empirical_distribution"` vs `formation_model = "cfd_basilisk"` (v2).

### 7.3 Droplet Classes

| Class | Diameter | Behaviour |
| --- | --- | --- |
| Small / aerosol | < 5 µm | Follows puff, long airborne, evaporates to nucleus |
| Mid | 5–100 µm | Mixed: follows puff then falls / evaporates |
| Large / ballistic | > 100 µm | Overshoots puff, falls fast, deposits near source |

---

## 8. Layer 4 — Puff / Cloud Transport Model

This is the core that makes the model useful. Use Bourouiba puff theory as default reduced-order model.

### 8.1 Bourouiba Puff Model (Default)

- Ejection phase: 0–150 ms, jet-like, momentum-dominated
- Puff phase: >150 ms, freely evolving turbulent puff
- Entrainment coefficient: α = 0.24
- Drag parameter: C = 0.22
- Virtual origin: t_vo = 0.002 s, z_vo = 0.26 m (Liu et al. calibration, document as one calibration, not universal)
- Injection: t_inj = 0.085 s, z_inj = 0.33 m (same calibration)

Equations to implement exactly as in Liu et al. / Bourouiba:

- Centre: `zc(t)` from puff theory power-law, with `zc - zinj + zvo` term
- Max extent: `zmax(t) = zc(t) + α * (zc(t) - zinj + zvo)`
- **CRITICAL:** `zmax` is a LOWER BOUND for farthest extent, not a max. Chaotic realisations exceed it. Document this in every output.
- Radius: `R(t) = α * (zc(t) - zinj + zvo)`

### 8.2 Evaporation Model

- D²-law: `D² = D0² - k' * t`
- Effective evaporation coefficient `k'`:
  - Dry: `k' = 2.5e-7 m²/s`
  - Humid: `k' = 1.0e-9 m²/s`
  - Interpolate by RH in v1, document as simplified
- Non-volatile fraction: ψ0 = 1% (0.01)
- Terminal nucleus diameter: `D_nv = D0 * ψ0^(1/3)`
- When D reaches D_nv, droplet becomes nucleus, stops evaporating
- Humidity effect to reproduce: dry conditions → >4x more airborne nuclei than humid (Liu et al.)

### 8.3 Fallout Model

- Discrete fallout: droplet stays in cloud until settling speed ≈ cloud speed, then falls out
- Continuous fallout: adapt sedimentation from turbulent fluids (Bourouiba)
- v1 implementation: discrete fallout only, with continuous as documented TODO
- Settling velocity: Stokes law with Cunningham correction for <10 µm, document formula
- Gravity: 9.81 m/s²

### 8.4 Room / Environment Model

- `puff/room.py`:
  - `ventilation_decay(air_changes_per_hour, t) -> factor`
  - `wind_advection(wind_speed, wind_direction, t) -> displacement vector`
  - `wall_deposition(distance_to_wall) -> flag` — if puff hits wall, stop + deposit
  - Room is a box: length, width, height, source position, source direction. Default: infinite / outdoor if no room given.

### 8.5 Functions To Implement

- `puff/bourouiba.py`: `puff_trajectory(t_array, peak_velocity, exhaled_volume_L, alpha=0.24, C=0.22) -> (centre, radius, max_extent)`
- `puff/evaporation.py`: `evaporate_diameter(D0_um, t_s, RH_pct, T_C) -> D_um`
- `puff/fallout.py`: `is_fallen_out(diameter_um, cloud_speed_ms, t_s) -> bool`
- `puff/room.py`: `apply_room_effects(trajectory, room, ventilation, wind)`

---

## 9. Interventions — Mask + Head Angle

These are first-class inputs, not hacks.

| Intervention | Effect (Pendar & Pascoa, OpenFOAM) | How to implement in v1 |
| --- | --- | --- |
| No mask | Baseline | No change |
| Cloth mask | Reduce range, increase spread, leak at edges | Range × 0.55, spread angle × 1.8, leak fraction 0.25 |
| Surgical mask | Reduce range | Range × 0.45, spread angle × 1.6, leak fraction 0.15 |
| N95 | Strong reduction | Range × 0.30, spread angle × 1.4, leak fraction 0.05 |
| Hand | Partial block | Range × 0.50, direction down 30°, leak 0.30 |
| Elbow | Partial block | Range × 0.55, direction down 45°, leak 0.20 |
| Head bent down | Contamination area × 0.75 | Range × 0.85, direction down 45° |
| Head angle 0–90° | Interpolate | Direction vector rotates down, range scales cos(angle) |

**CRITICAL:** Label all mask factors as "scenario multipliers fitted to Pendar results, not measured filtration efficiencies." Do NOT claim N95 = 95% protection. Filtration ≠ sneeze range reduction.

- `scenarios/masks.py`: `apply_mask(result, mask_type) -> modified result`
- `scenarios/presets.py`: See Section 10.

---

## 10. Game Integration — This Is A Core Feature, Not An Afterthought

### 10.1 Design Goal

A game dev should be able to do this in <10 lines:

```python
from sneezelab import simulate, export_unity
result = simulate(preset="violent_allergy_indoor_dry")
export_unity(result, "Assets/SneezePresets/violent_allergy.json")
```

And get a JSON that drives: particle system, animation timing, audio envelope, contamination zone, gameplay logic.

### 10.2 Game Presets To Ship In v1

| Preset ID | Peak Vel | Duration | Distribution | Env | Intervention | Use case |
| --- | --- | --- | --- | --- | --- | --- |
| `gentle_sneeze` | 8 m/s | 300ms | lognormal_bimodal | indoor, 45% RH | none | NPC background sneeze |
| `normal_sneeze` | 15.9 m/s | 430ms | han_bimodal | indoor, 45% RH | none | Default |
| `violent_allergy_indoor_dry` | 22 m/s | 500ms | pareto | indoor, 20% RH, poor vent | none | Survival / plague game, high spread |
| `suppressed_hand_sneeze` | 10 m/s | 350ms | lognormal_bimodal | indoor | hand | Stealth, close-quarters |
| `masked_sneeze` | 12 m/s | 430ms | han_bimodal | indoor | surgical | Hospital / pandemic sim |
| `outdoor_windy_sneeze` | 16 m/s | 430ms | pareto | outdoor, wind 3 m/s | none | Open-world |
| `child_sneeze` | 7 m/s | 300ms | lognormal_unimodal | indoor | none | **Label: extrapolated, not validated on children** |
| `double_sneeze_bout` | 15.9 m/s ×2 | 430ms ×2, 1.2s gap | han_bimodal | indoor | none | Comedy / animation |

### 10.3 Unity Export Format

`export/unity_export.py` must output (credits block from 2.3 is REQUIRED):

```json
{
  "credits": {
    "project": "SneezeLab",
    "motto": "Saving the World with each Sneeze.",
    "authors": ["Tanaka Zinyengere"],
    "copyright_holder": "Tanaka Zinyengere and Snashco LLC",
    "copyright": "Copyright (c) 2026 Tanaka Zinyengere and Snashco LLC",
    "code_license": "Apache-2.0",
    "data_license": "CC-BY-4.0",
    "ethical_use": "See LICENSE-ETHICAL-USE.md — nefarious use is prohibited",
    "repository": "https://github.com/tanakazinyengere/SneezeLabs",
    "citation": "Zinyengere, T. & Snashco LLC (2026). SneezeLab: Open-Source Sneeze Mechanics Model."
  },
  "sneezelab_version": "0.1.0",
  "preset": "violent_allergy_indoor_dry",
  "timing": {
    "duration_ms": 500,
    "peak_time_ms": 20,
    "peak_velocity_ms": 22.0,
    "velocity_curve": [{"t_ms": 0, "v_ms": 0}, {"t_ms": 20, "v_ms": 22.0}]
  },
  "emission": {
    "cone_vertical_deg": 15.1,
    "cone_horizontal_deg": 15.4,
    "droplet_cone_deg": 100,
    "droplet_count": 61650,
    "droplet_size_median_um": 72.0,
    "droplet_size_p90_um": 386.0
  },
  "particles": {
    "small_fraction": 0.35,
    "mid_fraction": 0.45,
    "large_fraction": 0.20,
    "small_lifetime_s": 10.0,
    "mid_lifetime_s": 3.0,
    "large_lifetime_s": 0.8,
    "small_speed_ms": 2.5,
    "large_speed_ms": 8.0
  },
  "puff": {
    "entrainment_alpha": 0.24,
    "drag_C": 0.22,
    "centre_m": [0.0, 0.33, 0.8, 1.2],
    "radius_m": [0.05, 0.15, 0.35, 0.6],
    "max_extent_p50_m": 2.1,
    "max_extent_p90_m": 3.4,
    "max_extent_p95_m": 4.0
  },
  "gameplay": {
    "contamination_radius_m": 2.1,
    "contamination_radius_p90_m": 3.4,
    "airborne_fraction_after_1s": 0.65,
    "airborne_fraction_after_10s": 0.28,
    "mask_multiplier": 1.0,
    "humidity_label": "dry"
  },
  "audio": {
    "envelope_peak_ms": 20,
    "envelope_duration_ms": 500,
    "intensity_0_1": 0.9
  },
  "disclaimer": "Scenario estimate, not a prediction for a specific person. See VALIDATION.md. SneezeLab is not a medical device."
}
```

### 10.4 Unreal / Godot Export

- Same structure, different file naming: `unreal_export.py` → `.json` with `Niagara` hints, `godot_export.py` → `.json` with `GPUParticles3D` hints.
- Do NOT require Unreal / Godot SDKs. JSON only in v1.
- Credits block is required in all three.

### 10.5 Gameplay Mechanics To Document in `docs/GAMES.md`

1. **Contamination zone:** Use `puff.max_extent_p90_m` as gameplay radius, `p50` as visual radius. Show both.
2. **Ventilation:** Air changes per hour decays airborne fraction exponentially. Document formula.
3. **Mask tradeoff:** Mask reduces range but increases leak sideways — good for stealth gameplay.
4. **Humidity:** Dry = longer airborne, Humid = faster fallout. Let players change humidity to change strategy.
5. **Bout:** Double sneeze = second puff interacts with first puff's turbulence. v1: model as two independent puffs 1.2s apart, document simplification.
6. **Stealth:** Sneeze sound radius = f(peak velocity). Provide `sound_radius_m` heuristic, label as game heuristic, not physics.
7. **Animation:** Head recoil curve = velocity curve inverted. Eye closure at peak. Torso compression 0–100ms before peak.

---

## 11. Safety, Ethics, Privacy

### 11.1 Disclaimer (Must Appear Everywhere)

> SneezeLab is a research and education tool. It is not a medical device. It does not diagnose, treat, or predict disease. It does not determine whether a sneeze is infectious. Scenario outputs are estimates under stated assumptions, not predictions for a specific person. Consult a qualified health professional for medical advice.

Place this in: README top, CLI `--help`, demo footer, export JSON, docs homepage.

### 11.2 Privacy

- v1: No microphone, no audio, no user data.
- If audio is added in v2: on-device only by default, no upload without explicit opt-in, no storage of raw audio, only counts/features, deletable.
- Never collect: name, age, location, health conditions without explicit research consent + IRB / ethics review.

### 11.3 Ethical Use Enforcement

See Section 2.4. This is not optional copy. It is a license condition.

---

## 12. README + Docs Requirements

### 12.1 README Structure (Agent Must Follow This Order)

1. Title: `SneezeLab — Saving the World with each Sneeze.`
2. One-line: What it is
3. Credits line: `By Tanaka Zinyengere, Snashco LLC`
4. Disclaimer (Section 11.1)
5. Ethical Use box: "You can use this repo — we advise you to use it to save the world and bring deeper solutions. Hard block: no nefarious use. See LICENSE-ETHICAL-USE.md"
6. Install + Quickstart (5 lines)
7. Game example (Unity export)
8. Licensing summary table (Section 2.2)
9. How to cite
10. Contributing

### 12.2 Repo Notice To Users — Include Verbatim In README

> **You can use this repo.**
> We advise you to use it to save the world, and to bring deeper solutions — safer classrooms, healthier hospitals, better ventilation, more believable games, better science education.
>
> **Hard block:** Do NOT use SneezeLab for any nefarious activities — including bioweapons, pathogen-spread optimisation, surveillance, harassment, or deception. See `LICENSE-ETHICAL-USE.md`. Violation terminates your license.
>
> **Saving the World with each Sneeze.**
> — Tanaka Zinyengere, Snashco LLC

---

## 13. Sources — Agent Must Read These Before Coding

Do not code from memory. Read at least the abstracts + methods of these:

1. **Han et al. 2021 — PIV airflow** — https://pmc.ncbi.nlm.nih.gov/articles/PMC8663001/ — Core airflow parameters: 430ms, 20ms peak, 15.9 m/s, gamma shape, 15.1°/15.4° angles.
2. **Tang et al. 2013 — Shadowgraph** — https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0059970 — Visible plume 0.6m, derived velocity 4.5 m/s, method matters.
3. **Han et al. 2013 — Droplet size** — https://pubmed.ncbi.nlm.nih.gov/24026469/ — Unimodal GM 360.1 µm, bimodal GM 74.4 µm, peaks 386.2 µm + 72.0 µm.
4. **Pairetti et al. 2021 — Numerical cough machine** — https://ar5iv.labs.arxiv.org/html/2101.05662 — VOF, Basilisk, N(d) ~ d^-3.32, 30 m/s air stream, sheet/ligament breakup.
5. **Bourouiba et al. 2014 — Violent expiratory events** — https://dspace.mit.edu/handle/1721.1/101386 — Multiphase turbulent buoyant cloud, discrete + continuous fallout.
6. **Liu et al. 2021 — LES + humidity** — https://pmc.ncbi.nlm.nih.gov/articles/PMC8110525/ — 1L, 20 m/s, 61,650 droplets, Pareto B=0.061m, dry >4x nuclei, entrainment 0.24, drag 0.22.
7. **Pendar & Pascoa 2020 — OpenFOAM sneeze/cough** — https://pmc.ncbi.nlm.nih.gov/articles/PMC8726427/ — Eulerian-Lagrangian, safe distance ~4m, mask → 1/3 area, head bend → 3/4 area.
8. **Rui et al. 2025 — Sneeze reflex review** — https://pmc.ncbi.nlm.nih.gov/articles/PMC12098519/ — Trigeminal, MrgprC11+, NMB, TRPV1, SEZ, cVRG.
9. **Hansen & Mygind 2002 — Frequency baseline** — https://pubmed.ncbi.nlm.nih.gov/12012947/ — 80 people, 14 days, >95% <4 sneezes + nose blows/day. Diary, not acoustic.
10. **Holzmann — OpenFOAM sneezing case** — https://holzmann-cfd.com/community/training-cases/sneezing-simulation — DPMFoam, GPLv3, Han bimodal, training case not validated model.
11. **OpenFOAM licensing** — https://www.openfoam.com/licensing — GPL, does not force proprietary code to be open if used as tool.
12. **VocalSound** — https://arxiv.org/abs/2205.03433 — 21,024 recordings, 3,365 subjects, for detection, not mechanics.
13. **Licensing references (for agent, not for physics):** Apache-2.0 — https://www.apache.org/licenses/LICENSE-2.0 , CC-BY-4.0 — https://creativecommons.org/licenses/by/4.0/ , OpenMDW — https://openseed.org/openmdw/ (note: OpenMDW is for neural weights — NOT needed here because SneezeLab has no weights, do NOT apply it)

---

## 14. Milestones — Build In This Order, Do Not Skip

### Milestone 0 — Repo + Skeleton + Licensing (Day 1)
- [ ] Init repo, create ALL licensing files from Section 2.7, README with disclaimer + ethical use + credits, .gitignore, pyproject.toml (Python 3.10+)
- [ ] Create folder structure from Section 3
- [ ] Create Pydantic models from Section 4 (empty logic, just schemas)
- [ ] Create parameter YAML files with at least 10 entries, all with source fields + CC-BY header
- [ ] Create source headers on every `.py` file
- [ ] CI: pytest + ruff + mypy, must pass on empty logic
- [ ] Test `test_licensing.py` passes: all license files exist, all exports contain credits, all `.py` files have header

### Milestone 1 — Parameters + Airflow (Day 1–2)
- [ ] Full parameter registry with load / get / list / validate
- [ ] `airflow/velocity.py`: gamma curve, sampling, volume check
- [ ] `airflow/geometry.py`: cone, mouth area, head direction
- [ ] Tests: peak timing, duration range, non-negative curve, reproducibility with seed
- [ ] Notebook 01: reproduce Han velocity curve figure

### Milestone 2 — Droplets (Day 2–3)
- [ ] All 4 distributions in Section 7.1
- [ ] Droplet velocity sampling with <10% >8 m/s check
- [ ] Droplet classes + stats
- [ ] Tests: median / p90 within 20% of Han values for each distribution
- [ ] Notebook 02: droplet size histograms vs Han

### Milestone 3 — Puff + Evaporation + Fallout (Day 3–4)
- [ ] Bourouiba puff trajectory
- [ ] Evaporation D²-law + nucleus formation
- [ ] Discrete fallout + Stokes settling
- [ ] Room + ventilation + wind
- [ ] Tests: centre monotonic, radius growing, airborne fraction decreases with time, dry > humid airborne
- [ ] Notebook 03: puff trajectory vs Bourouiba theory
- [ ] Notebook 04: humidity effect, must show dry > humid

### Milestone 4 — Reflex + Full Simulation + Monte Carlo (Day 4–5)
- [ ] Reflex trigger + bout
- [ ] `simulation/sneeze.py`: `simulate(input) -> result` — single sneeze end-to-end
- [ ] `simulation/monte_carlo.py`: `monte_carlo(input, n) -> batch result` with percentiles
- [ ] `simulation/results.py`: summary stats, warnings, parameter versions, credits
- [ ] Tests: Monte Carlo percentiles stable with seed, warnings fire on extrapolation

### Milestone 5 — Interventions + Scenarios + Presets (Day 5)
- [ ] Masks + head angle from Section 9
- [ ] All 8 game presets from Section 10.2
- [ ] Notebook 05: mask + head angle, must show mask → ~1/3 area, head bend → ~3/4 area under Pendar conditions

### Milestone 6 — Export + CLI + Demo (Day 5–6)
- [ ] JSON / CSV export (with credits + ethical notice, test enforced)
- [ ] Unity / Unreal / Godot export with format from Section 10.3
- [ ] CLI: `run`, `monte-carlo`, `validate`, `export`, `preset list`
- [ ] Demo: Streamlit or Gradio, sliders for peak velocity, duration, humidity, mask, head angle → range distribution chart + puff animation, footer with motto + credits + disclaimer + ethical use
- [ ] Example scripts in `examples/`

### Milestone 7 — Validation + Docs + Release (Day 6–7)
- [ ] `validation/checks.py`: all checks from Section 15, must pass in CI
- [ ] `docs/PARAMETERS.md`: every parameter with source
- [ ] `docs/VALIDATION.md`: what passes, what fails, what is extrapolated
- [ ] `docs/GAMES.md`: game mechanics from Section 10.5
- [ ] `docs/ARCHITECTURE.md`: module map
- [ ] `docs/LICENSING.md`: plain-English licensing explainer
- [ ] `CITATION.cff`, `CONTRIBUTING.md`, `CHANGELOG.md`
- [ ] Tag v0.1.0, publish to GitHub, PyPI if possible

---

## 15. Validation — Automated Tests That Must Pass

Create `validation/checks.py` with these checks. Each returns `pass / fail / warn` + message + expected vs actual.

| ID | Check | Expected |
| --- | --- | --- |
| V-AIR-01 | Default peak velocity | 15.9 m/s ± 0.5 |
| V-AIR-02 | Default duration | 430 ms ± 20 |
| V-AIR-03 | Peak time | 20 ms ± 5 |
| V-AIR-04 | Vertical angle | 15.1° ± 1 |
| V-AIR-05 | Horizontal angle | 15.4° ± 1 |
| V-AIR-06 | Sampled peak velocity range | 95% within 9.88–23.5 |
| V-DROP-01 | Han bimodal median | 60–90 µm |
| V-DROP-02 | Han unimodal median | 300–420 µm |
| V-DROP-03 | Fraction >8 m/s | <15% (target <10%) |
| V-DROP-04 | Droplet spread | Mean ~100° cone, not 15° |
| V-PUFF-01 | Centre monotonic increasing | True for 0–2s |
| V-PUFF-02 | Radius monotonic increasing | True for 0–2s |
| V-PUFF-03 | Max extent = lower bound | Documented, not treated as hard max |
| V-PUFF-04 | Dry > humid airborne | Airborne fraction dry > humid at 1s and 10s |
| V-PUFF-05 | Evaporation | D decreases, stops at D_nv |
| V-MASK-01 | Surgical mask range | 0.35–0.55× baseline |
| V-HEAD-01 | Head bend area | 0.65–0.85× baseline |
| V-REPRO-01 | Same seed = same output | Exact match for velocity curve + droplet sample |
| V-SCHEMA-01 | All exports validate | JSON schema passes, no NaN, no inf |
| V-LIC-01 | All license files exist | LICENSE-CODE, LICENSE-DATA, LICENSE-DOCS, LICENSE-ETHICAL-USE.md, TRADEMARK.md, COMMERCIAL-LICENSE.md, NOTICE, CITATION.cff |
| V-LIC-02 | Every .py has header | Contains "Tanaka Zinyengere and Snashco LLC" + "Apache" |
| V-LIC-03 | Every export has credits | Contains credits block + motto + ethical_use |
| V-LIC-04 | Demo footer has credits | Contains motto + Snashco LLC + disclaimer |

If any `fail`, CI must fail. Warnings do not fail CI but must be logged.

---

## 16. CLI Spec

```bash
# Single sneeze
sneezelab run --preset normal_sneeze --seed 42 --output result.json

# Monte Carlo
sneezelab monte-carlo --preset violent_allergy_indoor_dry --n 1000 --seed 123 --output mc.json

# Validate
sneezelab validate --verbose

# Export for game
sneezelab export --preset normal_sneeze --format unity --output Assets/normal_sneeze.json
sneezelab export --preset masked_sneeze --format unreal --output masked.json
sneezelab export --preset outdoor_windy_sneeze --format godot --output outdoor.json

# List presets + parameters
sneezelab preset list
sneezelab param list
sneezelab param show peak_velocity
```

All CLI commands must support `--help` and `--json` output. `--help` must show motto + credits + ethical use line.

---

## 17. Demo Spec

- Framework: Streamlit (preferred) or Gradio
- File: `demo/app.py`
- Controls (sliders / selects):
  - Preset selector
  - Peak velocity: 5–30 m/s
  - Duration: 100–800 ms
  - Humidity: 10–90%
  - Temperature: 15–30°C
  - Mask: none / cloth / surgical / N95 / hand / elbow
  - Head angle: 0–90° down
  - Droplet distribution: 4 options
  - N samples: 100–5000
- Outputs:
  - Velocity-time curve chart
  - Droplet size histogram
  - Puff centre + radius over time chart
  - Range distribution histogram (p50 / p90 / p95)
  - Airborne fraction over time
  - Warnings panel
  - Export JSON button (Unity format, with credits)
  - Disclaimer + Ethical Use + Credits footer
- Must run with: `streamlit run demo/app.py` or `python -m sneezelab.demo`

---

## 18. Code Quality Rules

- Python 3.10+, type hints everywhere, Pydantic v2, NumPy, SciPy, Matplotlib for notebooks
- No `print()` in library code. Use `logging`.
- No global mutable state. Pass `rng` explicitly.
- Every function: docstring with Args, Returns, Source, Valid range, Warning if extrapolated.
- Every parameter: must come from registry, never hardcoded in logic. If you hardcode, add `# TODO: move to registry` + test fails if TODO remains in v1 release.
- Tests: pytest, coverage ≥80% for `simulation/`, `puff/`, `droplets/`, `airflow/`
- Formatting: `ruff format`, lint: `ruff check`, types: `mypy`
- Reproducibility: `seed` must be threaded through all sampling. Use `np.random.default_rng(seed)`.

---

## 19. What To Deliver At End Of v1

- [ ] GitHub repo link (public)
- [ ] `pip install -e .` works
- [ ] `sneezelab validate` passes
- [ ] `pytest` passes (including `test_licensing.py`)
- [ ] Demo runs
- [ ] 6 notebooks run without error
- [ ] 8 game presets export to Unity/Unreal/Godot JSON (all with credits)
- [ ] README with disclaimer, install, quickstart, game example, licensing, ethical use, credits
- [ ] All licensing files from Section 2.7 present
- [ ] CHANGELOG v0.1.0
- [ ] Short video / GIF of demo (optional but preferred)

---

## 20. Common Pitfalls — Do NOT Do These

1. Do NOT use 100 m/s sneeze velocity. That is an old Wells estimate, debunked by modern PIV / shadowgraph. Use 15.9 m/s default.
2. Do NOT use 15° cone for droplets. Airflow cone is 15°, droplet spread is ~100°.
3. Do NOT treat `zmax` as hard max. It is a lower bound for farthest extent.
4. Do NOT claim mask = filtration %. Mask effect here is range / area reduction in a scenario, not filtration.
5. Do NOT claim 4 sneezes/day = diagnosis. Hansen baseline is diary + nose blows, 80 people, 2002, not a diagnostic threshold.
6. Do NOT copy GPL code. Depend externally.
7. Do NOT build audio / diagnosis / health scoring in v1.
8. Do NOT output a single number without uncertainty.
9. Do NOT extrapolate to children / elderly / diseased without warning label.
10. Do NOT forget seed / reproducibility.
11. Do NOT ship MIT-only. Ship the full layered licensing from Section 2.
12. Do NOT strip credits from any export, demo, or notebook.
13. Do NOT soften the Ethical Use Addendum.
14. Do NOT claim SneezeLab is a fine-tune of Llama/Qwen/Gemma. It is from scratch.

---

## 21. First Task For Agent

1. Read this file fully.
2. Read sources 1, 2, 3, 5, 6 from Section 13 (abstract + methods minimum).
3. Create repo skeleton from Section 3 + ALL licensing files from Section 2.7.
4. Implement Milestone 0 + Milestone 1.
5. Run `sneezelab validate` and `pytest` (including licensing tests).
6. Report: what is done, what is blocked, what parameters need clarification.

Do NOT start with demo or game export. Start with licensing + parameters + airflow + tests. Validation before visuals.

---

*End of brief. Build it clean, cite everything, credit Tanaka Zinyengere and Snashco LLC everywhere, protect the brand, block nefarious use, ship v0.1.0.*
*Saving the World with each Sneeze.*
