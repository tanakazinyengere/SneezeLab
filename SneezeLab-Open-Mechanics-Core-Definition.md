# SneezeLab — What The Open Mechanics Core Will Be, Exactly

**Project:** SneezeLab
**Parent brand:** SnoozeAI
**Owner:** Tanaka Zinyengere, Snashco LLC
**Motto:** Saving the World with each Sneeze.
**Version:** v0.1.0 — Core Definition Doc
**Status:** This is the canonical definition. If a feature is not in this doc, it is NOT in the core.

---

## 1. One-Sentence Definition

**The SneezeLab Open Mechanics Core is an open, validated, probabilistic Python model that turns a sneeze into numbers: how fast the air moves, how big the droplets are, how far the puff travels, how fast it evaporates, and how much stays airborne — with uncertainty on every output.**

It is not an app. It is not a detector. It is not a diagnosis. It is the physics engine that apps, games, and research tools build on top of.

---

## 2. What The Core Is — In Plain Language

Imagine a sneeze as 5 stages. The core models all 5:

```
TRIGGER  →  AIRFLOW  →  DROPLETS  →  PUFF / CLOUD  →  FALLOUT
 (why)      (how fast)   (how big)    (how far)        (what lands / what stays)
```

| Stage | Question it answers | Example output |
| --- | --- | --- |
| 1. Trigger / Reflex | How likely is a sneeze, and is it a single or a bout? | p = 0.62, bout = 2 sneezes, 1.2s apart |
| 2. Airflow | How does air velocity rise and fall over time? | Peak 15.9 m/s at 20 ms, duration 430 ms |
| 3. Droplets | How many droplets, what sizes, what speeds? | 61,650 droplets, median 74 µm, <10% over 8 m/s |
| 4. Puff / Cloud | How far does the cloud go, how big does it get? | Centre 1.8 m at 1s, radius 0.45 m, max extent p90 = 3.4 m |
| 5. Evaporation + Fallout | What evaporates, what falls, what stays airborne? | After 10s: 28% airborne, 72% deposited |

Every output comes with a distribution, not a single number:
`p50 = 2.1 m, p90 = 3.4 m, p95 = 4.0 m`

---

## 3. What The Core Contains — Exact Module List (v1)

The core is **7 modules + 1 parameter registry**. Nothing else is core.

### 3.1 `parameters/` — The Single Source Of Truth

The core's brain. No physics constants live anywhere else.

- `airflow.yaml` — peak velocity, duration, peak time, spread angles, mouth width
- `droplets.yaml` — size distributions, velocity stats, droplet classes
- `puff.yaml` — entrainment α = 0.24, drag C = 0.22, virtual origin, injection
- `reflex.yaml` — trigger probabilities, bout distribution
- `baseline.yaml` — frequency baseline (Hansen), room defaults, humidity defaults

Every parameter entry must have:
`value, unit, source, source_url, population, n, method, uncertainty, valid_range, last_reviewed`

**Rule:** If a number is not in `parameters/`, it does not exist in the core.

### 3.2 `reflex/` — Trigger + Bout (Probabilistic Only)

**Files:** `triggers.py`, `bout.py`

**What it does:**
- `trigger_probability(trigger, person, environment) -> 0.0–0.95`
  - Inputs: trigger type (dust, pollen, smoke, capsaicin, cold air, bright light, allergen, infection, unknown), intensity 0–1, sensitivity 0–1
  - Output: probability, capped at 0.95. Never claims certainty.
  - Default mapping is a documented heuristic, NOT clinical: capsaicin 0.80, allergen 0.60, smoke 0.55, infection 0.50, pollen 0.45, dust 0.35, cold air 0.25, bright light 0.20, unknown 0.15
- `sample_bout_size() -> int`
  - 1 = 55%, 2 = 30%, 3 = 10%, 4+ = 5% — labelled as placeholder prior, not published fact
- `sample_inter_sneeze_interval_s() -> float`
  - Lognormal, median 1.2s, range 0.3–5.0s — placeholder prior

**What it does NOT do:**
No diagnosis. No allergy vs infection classifier. No gene model. No medication model.

### 3.3 `airflow/` — Velocity Curve + Geometry

**Files:** `velocity.py`, `geometry.py`

**What it does:**
- `gamma_velocity_curve(t_ms, peak, peak_time, duration) -> velocity_ms`
  - Shape: fast rise, slower decay. Peaks at ~20 ms.
  - Must start near 0, end near 0, never negative.
- `sample_peak_velocity(rng) -> float`
  - Default mean 15.9 m/s, range 9.88–23.5 m/s (Han et al. 2021, PIV, n=10)
- `sample_duration(rng) -> float`
  - Default median 430 ms, range 123–828 ms
- `sample_spread_angles(rng) -> (vertical, horizontal)`
  - Default 15.1° vertical, 15.4° horizontal — **airflow cone only**
- `mouth_area_m2(mouth_width_m) -> float`
  - Ellipse approximation. Default width 4.3 cm (mean of Han male 4.7 cm / female 3.9 cm)
- `head_direction(head_angle_deg) -> vector`
  - 0° = straight ahead, + = down

**Critical distinction the core enforces:**
- Airflow cone = ~15° (narrow)
- Droplet spread = ~100° (wide)
- These are different. The core never confuses them.

### 3.4 `droplets/` — Size + Velocity + Classes

**Files:** `distributions.py`, `formation.py`

**What it does:**
- `sample_diameters(n, distribution, rng) -> array in µm`
  - Supports all 4 distributions:
    1. `lognormal_unimodal` — Han: GM 360.1 µm, GSD 1.5
    2. `lognormal_bimodal` — Han: overall GM 74.4 µm, GSD 1.7; peaks 386.2 µm (GSD 1.8) + 72.0 µm (GSD 1.5)
    3. `pareto` — Liu / Bourouiba: Ne(D) = B / D², B = 0.061 m, 1–1000 µm, 61,650 droplets for 1L at 20 m/s
    4. `han_bimodal` — Alias for (2), matching Holzmann OpenFOAM case
  - Default: `han_bimodal`
- `sample_droplet_velocities(n, air_curve, rng) -> array in m/s`
  - Mean 2.0–5.4 m/s, <10% over 8 m/s, avg max 16.5 m/s
  - Small droplets follow air. Large droplets are ballistic.
- `droplet_stats()` — median, p10, p90, mean, fractions by class
- `formation.py` in v1: documents sheet → ligament → droplet breakup physics (Dimotakis, Weber, Reynolds) but does NOT simulate breakup. Label: `formation_model = "empirical_distribution"`. CFD breakup is v2.

**Droplet classes (core vocabulary):**

| Class | Diameter | Behaviour |
| --- | --- | --- |
| Small / aerosol | < 5 µm | Follows puff, long airborne, evaporates to nucleus |
| Mid | 5–100 µm | Mixed: follows puff, then falls / evaporates |
| Large / ballistic | > 100 µm | Overshoots puff, falls fast, deposits near source |

### 3.5 `puff/` — Cloud Transport (The Heart Of The Core)

**Files:** `bourouiba.py`, `evaporation.py`, `fallout.py`, `room.py`

**What it does:**

**a) Bourouiba puff trajectory — `bourouiba.py`**
- `puff_trajectory(t, peak_velocity, exhaled_volume_L) -> (centre_m, radius_m, max_extent_m)`
- Ejection phase: 0–150 ms, jet-like, momentum-dominated
- Puff phase: >150 ms, freely evolving turbulent puff
- Entrainment α = 0.24, Drag C = 0.22
- Virtual origin: t_vo = 0.002 s, z_vo = 0.26 m
- Injection: t_inj = 0.085 s, z_inj = 0.33 m
- Centre: power-law from puff theory
- Radius: `R(t) = α * (zc - zinj + zvo)`
- Max extent: `zmax(t) = zc(t) + α * (zc - zinj + zvo)`
- **CRITICAL: `zmax` is a LOWER BOUND for farthest extent, not a max.** Chaotic realisations exceed it. Every output must say this.

**b) Evaporation — `evaporation.py`**
- `evaporate_diameter(D0_um, t_s, RH_pct, T_C) -> D_um`
- D²-law: `D² = D0² - k' * t`
- k' dry = 2.5e-7 m²/s, humid = 1.0e-9 m²/s, interpolate by RH in v1
- Non-volatile fraction ψ0 = 1%
- Terminal nucleus: `D_nv = D0 * ψ0^(1/3)` — stops evaporating here
- Must reproduce: dry → >4x more airborne nuclei than humid (Liu et al.)

**c) Fallout — `fallout.py`**
- `is_fallen_out(diameter, cloud_speed, t) -> bool`
- Discrete fallout in v1: droplet stays in cloud until settling speed ≈ cloud speed, then falls out
- Settling: Stokes law + Cunningham correction for <10 µm
- Continuous fallout: documented TODO, not v1

**d) Room / Environment — `room.py`**
- `ventilation_decay(ACH, t) -> factor`
- `wind_advection(wind_speed, wind_direction, t) -> displacement`
- `wall_deposition(distance_to_wall) -> flag` — puff hits wall → stop + deposit
- Room = box (L, W, H, source position, source direction). Default = infinite / outdoor if no room given.

### 3.6 `scenarios/` — Masks, Head Angle, Environments, Presets

**Files:** `masks.py`, `environments.py`, `presets.py`

**What it does:**
- Masks (scenario multipliers fitted to Pendar & Pascoa, NOT filtration %):
  - Cloth: range ×0.55, spread ×1.8, leak 0.25
  - Surgical: range ×0.45, spread ×1.6, leak 0.15
  - N95: range ×0.30, spread ×1.4, leak 0.05
  - Hand: range ×0.50, direction down 30°, leak 0.30
  - Elbow: range ×0.55, direction down 45°, leak 0.20
- Head angle: 0–90° down, range scales cos(angle), direction rotates down. Head bent = contamination area ×0.75.
- Environments: temperature, humidity, wind, room volume, ACH, ventilation label
- 8 game presets (see Section 6)

### 3.7 `simulation/` — Orchestrator + Monte Carlo

**Files:** `sneeze.py`, `monte_carlo.py`, `results.py`

**What it does:**
- `simulate(input) -> SneezeResult`
  - One sneeze, end-to-end: reflex → airflow → droplets → puff → evaporation → fallout → room
- `monte_carlo(input, n) -> BatchResult`
  - n = 100–5000 sneezes, same input, different seeds
  - Returns percentiles: p10, p50, p90, p95 for range, airborne fraction, etc. + full samples if requested
- `results.py` — summary stats, warnings, parameter versions, credits
- Deterministic: same seed + same inputs = same outputs. Always.

**What it does NOT do:**
No real-time CFD. No per-person prediction. No health scoring.

### 3.8 `validation/` — Proof The Core Is Right

**Files:** `checks.py`, `fixtures.py`

**What it does:**
Automated checks that run in CI. If any FAIL, CI fails.

| Check | Expected |
| --- | --- |
| Default peak velocity | 15.9 m/s ± 0.5 |
| Default duration | 430 ms ± 20 |
| Peak time | 20 ms ± 5 |
| Vertical / horizontal angle | 15.1° / 15.4° ± 1° |
| Han bimodal median | 60–90 µm |
| Han unimodal median | 300–420 µm |
| Fraction >8 m/s | <15% (target <10%) |
| Puff centre / radius | Monotonic increasing 0–2s |
| Dry > humid airborne | True at 1s and 10s |
| Evaporation | D decreases, stops at D_nv |
| Surgical mask range | 0.35–0.55× baseline |
| Head bend area | 0.65–0.85× baseline |
| Same seed = same output | Exact match |
| Exports validate | No NaN, no inf, credits present |

---

## 4. What The Core Is NOT — Hard Boundaries

| NOT in core | Why | Where it lives (if anywhere) |
| --- | --- | --- |
| **Not a neural AI model** | No weights, no training, no fine-tune | N/A — core is equations + distributions |
| **Not Llama / Qwen / Gemma** | Built from scratch from published research | N/A — no base-model license inheritance |
| **Not a sneeze detector** | No audio, no microphone, no classification | Future: separate `SnoozeAI Detector` module, not core |
| **Not a diagnosis tool** | No disease, allergy, COVID, flu prediction | Never |
| **Not a "safe distance" calculator** | Outputs are distributions, not guarantees | Demo must show p50/p90/p95, never one number |
| **Not CFD** | No OpenFOAM / Basilisk solver in v1 | v2+ optional backend, external dependency only, never copied in |
| **Not a game engine plugin** | Core outputs JSON. Engines consume JSON. | `export/` is a thin layer on top of core, not core itself |
| **Not a medical device** | Research + education only | Disclaimer everywhere |
| **Not a bioweapon tool** | Hard block — see licensing doc | `LICENSE-ETHICAL-USE.md` |

**If someone asks "does the core do X?" and X is in the right column above, the answer is NO.**

---

## 5. Inputs → Outputs — Exact API (v1)

### 5.1 Input

```python
from sneezelab import SneezeInput, PersonProfile, Trigger, Environment, Intervention

inp = SneezeInput(
    person=PersonProfile(
        mouth_width_m=0.043,
        exhaled_volume_L=1.0,
        sensitivity=0.5,
    ),
    trigger=Trigger(type="dust", intensity=0.6, duration_s=1.0),
    environment=Environment(
        temperature_C=20.0,
        relative_humidity_pct=45.0,
        wind_speed_ms=0.0,
        ventilation_label="normal",
    ),
    intervention=Intervention(
        mask="none",
        head_angle_deg=0.0,
    ),
    droplet_distribution="han_bimodal",
    seed=42,
    n_droplets=10000,
    n_samples=1000,
)
```

### 5.2 Single Sneeze

```python
from sneezelab import simulate

result = simulate(inp)

# result.velocity_curve.peak_velocity_ms  -> 15.9
# result.velocity_curve.duration_ms       -> 430
# result.droplets.diameter_median_um      -> ~74
# result.droplets.fraction_small_lt_5um   -> 0.35
# result.puff.centre_m                    -> [0.0, 0.33, 0.8, 1.2, ...]
# result.puff.radius_m                    -> [0.05, 0.15, 0.35, 0.6, ...]
# result.puff.max_extent_m                -> [0.1, 0.4, 1.1, 1.8, ...]
# result.summary["range_p50_m"]           -> 2.1
# result.summary["range_p90_m"]           -> 3.4
# result.summary["airborne_after_10s"]    -> 0.28
# result.warnings                         -> []
# result.credits                          -> { project, motto, copyright_holder, ... }
```

### 5.3 Monte Carlo

```python
from sneezelab import monte_carlo

batch = monte_carlo(inp, n=1000)

# batch.range_p50_m  -> 2.1
# batch.range_p90_m  -> 3.4
# batch.range_p95_m  -> 4.0
# batch.airborne_after_1s_p50  -> 0.65
# batch.samples  -> full array of 1000 runs (if requested)
```

### 5.4 Game Export

```python
from sneezelab import simulate, export_unity

result = simulate(inp)
export_unity(result, "Assets/SneezePresets/normal_sneeze.json")
# JSON includes: timing, emission, particles, puff, gameplay, audio envelope,
# disclaimer, credits (required, cannot be stripped)
```

---

## 6. Presets — 8 Shipped With Core

| Preset ID | Peak Vel | Duration | Distribution | Env | Intervention | Use case |
| --- | --- | --- | --- | --- | --- | --- |
| `gentle_sneeze` | 8 m/s | 300 ms | lognormal_bimodal | indoor, 45% RH | none | NPC background sneeze |
| `normal_sneeze` | 15.9 m/s | 430 ms | han_bimodal | indoor, 45% RH | none | Default |
| `violent_allergy_indoor_dry` | 22 m/s | 500 ms | pareto | indoor, 20% RH, poor vent | none | Survival / plague game, high spread |
| `suppressed_hand_sneeze` | 10 m/s | 350 ms | lognormal_bimodal | indoor | hand | Stealth, close-quarters |
| `masked_sneeze` | 12 m/s | 430 ms | han_bimodal | indoor | surgical | Hospital / pandemic sim |
| `outdoor_windy_sneeze` | 16 m/s | 430 ms | pareto | outdoor, wind 3 m/s | none | Open-world |
| `child_sneeze` | 7 m/s | 300 ms | lognormal_unimodal | indoor | none | **Label: extrapolated, not validated on children** |
| `double_sneeze_bout` | 15.9 m/s ×2 | 430 ms ×2, 1.2s gap | han_bimodal | indoor | none | Comedy / animation |

---

## 7. How The Core Is Used — 3 Layers On Top Of Core

The core is the bottom layer. Everything else builds on it, but is NOT core:

```
┌─────────────────────────────────────────┐
│  LAYER 3 — Apps / Games / Research      │  ← NOT core
│  Unity, Unreal, Godot, Streamlit demo,  │
│  ventilation tool, classroom demo        │
├─────────────────────────────────────────┤
│  LAYER 2 — Export / CLI / Demo          │  ← Thin wrapper, NOT core
│  export/ (Unity/Unreal/Godot JSON),      │
│  cli/ (run, monte-carlo, validate),      │
│  demo/app.py                             │
├─────────────────────────────────────────┤
│  LAYER 1 — OPEN MECHANICS CORE          │  ← THIS DOC
│  parameters, reflex, airflow, droplets, │
│  puff, scenarios, simulation, validation │
└─────────────────────────────────────────┘
```

**Rule for agent:** Build Layer 1 first. Do not start with demo or game export. Validation before visuals.

---

## 8. What Makes This Core Different From "Just A Sneeze Simulator"

1. **Cited, not invented.** Every default has a paper, a population, an n, a method. No magic numbers.
2. **Distributions, not point estimates.** Real sneezes vary. The core returns the variation.
3. **Method-aware.** Air velocity ≠ droplet velocity ≠ plume-front velocity. The core labels each.
4. **Game-ready by design.** Presets + JSON export are first-class, not an afterthought.
5. **Ethically licensed.** Open for good-faith use, hard block on nefarious use, credits to Tanaka Zinyengere and Snashco LLC in every export.
6. **Reproducible.** Seeded, versioned parameters, validation tests in CI.

---

## 9. Core Sources — The 6 Papers The Core Is Built On

| # | Paper | What core takes from it |
| --- | --- | --- |
| 1 | Han et al. 2021, PIV airflow | 430 ms, 20 ms peak, 15.9 m/s, gamma shape, 15.1°/15.4° |
| 2 | Han et al. 2013, droplet size | Unimodal 360 µm, bimodal 74 µm, peaks 386 µm + 72 µm |
| 3 | Bourouiba et al. 2014, violent expiratory events | Puff theory, discrete + continuous fallout |
| 4 | Liu et al. 2021, LES + humidity | Pareto B=0.061 m, 61,650 droplets, dry >4x nuclei, α=0.24, C=0.22 |
| 5 | Pendar & Pascoa 2020, OpenFOAM | Mask → 1/3 area, head bend → 3/4 area, ~4 m safe distance context |
| 6 | Tang et al. 2013, shadowgraph | Visible plume 0.6 m, derived velocity 4.5 m/s — method matters |

Full URLs + methods in the Agent Brief, Section 13.

---

## 10. v1 vs v2 — What Is Core Now vs Later

### v1 (Core — Build Now)
- [ ] Parameters registry with all YAML + sources
- [ ] Reflex, airflow, droplets, puff, evaporation, fallout, room
- [ ] Scenarios: masks, head angle, environments, 8 presets
- [ ] Simulation + Monte Carlo
- [ ] Validation checks (all must pass)
- [ ] Export JSON (Unity / Unreal / Godot) with credits
- [ ] CLI + demo

### v2 (NOT Core — Do NOT Build In v1)
- [ ] CFD backend (OpenFOAM / Basilisk) as external optional dependency
- [ ] Continuous fallout model (beyond discrete)
- [ ] Two-puff interaction for bouts (v1: two independent puffs)
- [ ] Audio / sneeze detection (separate SnoozeAI Detector module)
- [ ] Real-time / GPU version
- [ ] 3D visualisation

**Agent rule:** If it is in v2, do not build it in v1. Document it as TODO.

---

## 11. Success Criteria — Core Is Done When…

- [ ] `pip install -e .` works
- [ ] `sneezelab validate` passes all checks
- [ ] `pytest` passes (including licensing tests)
- [ ] `simulate()` returns a full result for all 8 presets
- [ ] `monte_carlo(n=1000)` returns stable p50/p90/p95 with same seed
- [ ] Dry > humid airborne at 1s and 10s
- [ ] Every export JSON contains credits + motto + ethical notice + disclaimer
- [ ] Demo runs: sliders → charts → export
- [ ] 6 notebooks run without error

---

## 12. Licensing Reminder (Summary — Full Spec In Agent Brief)

- Code: Apache-2.0 — `LICENSE-CODE`
- Data / Docs: CC-BY-4.0 — `LICENSE-DATA`, `LICENSE-DOCS`
- Ethical Use: Hard block on nefarious use — `LICENSE-ETHICAL-USE.md`
- Trademark: SneezeLab, SnoozeAI, Snashco LLC — `TRADEMARK.md`
- Commercial: Contact Snashco LLC — `COMMERCIAL-LICENSE.md`
- Credits: Tanaka Zinyengere and Snashco LLC — in every file, export, demo
- Motto: Saving the World with each Sneeze.

**Repo notice (verbatim in README):**
> You can use this repo. We advise you to use it to save the world, and to bring deeper solutions. Hard block: no nefarious use. See LICENSE-ETHICAL-USE.md.

---

*End of core definition. Build Layer 1 first. Cite everything. Credit Tanaka Zinyengere and Snashco LLC everywhere.*
*Saving the World with each Sneeze.*
