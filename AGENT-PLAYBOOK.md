# AGENT PLAYBOOK — How To Build SneezeLab (Sources, Data, Engine, Process)

**Project:** SneezeLab · **Owner:** Tanaka Zinyengere, Snashco LLC · **Motto:** Saving the World with each Sneeze.

You have been given 4 kinds of documents. Read them in this order:

1. `SneezeLab-Open-Mechanics-Core-Definition.md` — WHAT is in scope (and what is not). Scope authority.
2. `SneezeLab-Agent-Brief-FULL.md` — the build spec, data models, licensing, milestones, validation table.
3. **This file** — HOW to work: where sources and data come from, how to derive each equation, in what order to build, when to stop and ask.
4. The licence / README / docs files in this pack — copy them into the repo as-is (see Section 9).

You will receive no other instructions. If something is ambiguous, apply Section 8 (decision rules). Do not ask the owner for things this pack already answers.

---

## 1. Authority Order When Documents Disagree

1. **The published paper** beats every number in every doc here (including this one). Several numbers in the Brief were drafted by a previous AI pass and have not been checked against the papers by a human. Your job is to verify them.
2. Core Definition beats the Brief on scope.
3. The Brief beats this Playbook on licensing text, data models and milestones.
4. This Playbook beats the Brief on process.

When a paper contradicts a doc: use the paper's value, record it in `DECISIONS.md` (what the doc said, what the paper says, page/table/figure), and carry on. Never silently "fix" a number.

---

## 2. Environment Check (Do This First, 5 Minutes)

```bash
python --version                      # need 3.10+
pip --version
git --version
curl -sI https://pmc.ncbi.nlm.nih.gov | head -1   # network check
```

- **Network works** → follow Section 3 fully.
- **No network** → you cannot read the papers. Still build, using the Brief's numbers, but mark EVERY parameter `source_verified: false`, put a banner in `docs/PARAMETERS.md` saying "NOT VERIFIED AGAINST SOURCES", make `sneezelab validate` print a WARN for unverified parameters, and say so at the top of your status report. Do not pretend you read papers you did not read.

---

## 3. Where Sources Come From (Source Acquisition Protocol)

No datasets are needed to run SneezeLab. The only "data" is **numbers extracted from published papers**, stored in `sneezelab/parameters/data/*.yaml`. Raw audio (VocalSound / AudioSet) is NOT used in v1. Do not download it.

### 3.1 Source table — what to extract from each

| ID | Paper | URL | Extract | Feeds |
| --- | --- | --- | --- | --- |
| S1 | Han et al. 2021, PIV sneeze airflow | https://pmc.ncbi.nlm.nih.gov/articles/PMC8663001/ | peak velocity (mean, range), duration (mean, range), peak time, gamma-shape description, vertical/horizontal spread angles, mouth widths, n, subjects, room T/RH, PIV frequency | `airflow.yaml` |
| S2 | Tang et al. 2013, shadowgraph | https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0059970 | visible plume length, derived velocity, imaging method (used only to LABEL that method changes the number) | `airflow.yaml` notes, `VALIDATION.md` |
| S3 | Han et al. 2013, droplet size | https://pubmed.ncbi.nlm.nih.gov/24026469/ | unimodal GM/GSD, bimodal GM/GSD, both mode GMs/GSDs, droplet velocities (mean range, % > 8 m/s, avg max), droplet spread angle, n sneezes / subjects | `droplets.yaml` |
| S4 | Pairetti et al. 2021, numerical cough machine | https://ar5iv.labs.arxiv.org/html/2101.05662 | power-law exponent (≈ -3.32), air-stream speed, sheet/ligament breakup description, Dimotakis velocity, We / Re definitions | `droplets.yaml`, `formation.py` docstrings |
| S5 | Bourouiba et al. 2014, violent expiratory events | https://dspace.mit.edu/handle/1721.1/101386 | puff theory equations, entrainment definition, discrete + continuous fallout | `puff.yaml`, `bourouiba.py`, `fallout.py` |
| S6 | Liu et al. 2021, LES + humidity | https://pmc.ncbi.nlm.nih.gov/articles/PMC8110525/ | exhaled volume, inlet velocity, droplet count, Pareto B, size range, entrainment α, drag C, virtual origin, injection time/position, evaporation coefficients, non-volatile fraction, dry vs humid RH values, airborne-nuclei ratio | `puff.yaml` |
| S7 | Pendar & Pascoa 2020, OpenFOAM | https://pmc.ncbi.nlm.nih.gov/articles/PMC8726427/ | contamination-area ratios for mask and head bend, boundary conditions, distances | `masks` scenario factors, `VALIDATION.md` |
| S8 | Rui et al. 2025, sneeze reflex review | https://pmc.ncbi.nlm.nih.gov/articles/PMC12098519/ | reflex pathway description (text only; no numbers needed) | `reflex` docstrings |
| S9 | Hansen & Mygind 2002 | https://pubmed.ncbi.nlm.nih.gov/12012947/ | frequency baseline, n = 80, 14 days, diary method | `baseline.yaml` |
| S10 | Holzmann OpenFOAM sneezing case | https://holzmann-cfd.com/community/training-cases/sneezing-simulation | which bimodal parameters it uses (READ ONLY, **GPLv3 — never copy code or files**) | cross-check for `han_bimodal` |

### 3.2 Procedure for each source

1. Fetch the page (`curl -L` or your web tool). If the page is a PDF/HTML you can't parse, try the PMC/DOI/arXiv mirror. If all fail, mark the parameters from that source `source_verified: false` and move on.
2. Read abstract, methods, results tables, and figure captions. Extract only the numbers in the table above.
3. Write `docs/source-notes/<ID>.md` containing: citation, URL, access date, a **paraphrased** 3–5 line summary, and a table of extracted values with the location (Table / Figure / Section) each came from. **Do not paste paper text** (copyright). Short factual numbers are fine; sentences are not.
4. Compare each extracted value with the Brief. Match → set `source_verified: true`. Mismatch → paper wins, log in `DECISIONS.md`.
5. Write/refresh the YAML entry using the Brief's Section 4.3 schema, plus `source_verified` and `source_location` (e.g. "Table 2").
6. Fill `docs/PARAMETERS.md` from the YAML (generate it with a script, `scripts/gen_parameters_md.py`, so the two never drift).

### 3.3 Values that are NOT from papers (label honestly)

These are modelling choices or placeholders. Mark them `provenance: heuristic` or `provenance: placeholder_prior` in YAML and say so in docs:

- Trigger → probability table (dust 0.35 … capsaicin 0.80)
- Bout size distribution and inter-sneeze interval
- Mask multipliers (fitted scenario multipliers, NOT filtration)
- Mixture weights for the bimodal distribution (0.5/0.5 default)
- Droplet-velocity-vs-diameter rule (Section 4.4 below)
- Evaporation RH interpolation anchors
- Game-only values: sound radius, particle lifetimes, audio intensity

---

## 4. How To Build The Engine — Module By Module

Use `np.random.default_rng(seed)` and pass `rng` explicitly everywhere. Units: SI internally (m, s, kg); micrometres (µm) only for droplet diameters in the public API. All constants come from `parameters/registry.py`.

### 4.1 `parameters/registry.py`
- Load all YAML in `parameters/data/` with `yaml.safe_load`, validate each entry with a Pydantic `ParameterEntry` model (fields from Brief §4.3 + `source_verified`, `source_location`, `provenance`).
- API: `get(name) -> ParameterEntry`, `value(name) -> float`, `list() -> list[str]`, `validate_all() -> list[Issue]`, `versions() -> dict`.
- Fail loudly if a required field is missing.

### 4.2 `airflow/velocity.py`
- **Shape.** Han reports a gamma-like curve, fast rise, slow decay. Use
  `v(t) = Vp · (t/tp)^a · exp(a·(1 − t/tp))` for `t ≥ 0`. This is a gamma-shaped curve normalised so `v(tp) = Vp` exactly.
- **Choosing `a`.** Define the sneeze duration `D` as the time at which `v` falls to 2 % of `Vp` (document this definition). For given `tp` and `D`, solve `a` numerically (`scipy.optimize.brentq` on `a·(ln x + 1 − x) = ln 0.02`, with `x = D/tp`). Clamp `a` to `[0.15, 3.0]`.
- Expected behaviour: `a` comes out small for D = 430 ms and tp = 20 ms (long tail). That is correct.
- **Volume check.** Exhaled volume ≈ ∫ v(t) · A dt, where `A = mouth_area_m2`. Warn if outside 0.3–2.0 L. Do NOT rescale to hide a failing check; report it. (If the default fails, log it in `DECISIONS.md` and document that the curve describes the *peak-velocity envelope at the mouth plane*, not mean bulk flow.)
- **Sampling.** `sample_peak_velocity`: truncated normal or gamma, mean 15.9, truncated to [9.88, 23.5] (or fitted to the paper's SD if reported). `sample_duration`: lognormal, median 430 ms, truncated [123, 828]. `sample_spread_angles`: truncated normal about 15.1 / 15.4, range [10, 20].
- Tests: peak at `tp` (±1 ms on a 1 ms grid), non-negative, `v(0)≈0`, `v(D)≈0.02·Vp`, same seed → same samples.

### 4.3 `airflow/geometry.py`
- `mouth_area_m2(width)`: ellipse, `A = π/4 · width · height`, with `height = 0.5 · width` as a documented assumption (`provenance: heuristic`). Replace if the paper gives opening height.
- `head_direction(angle_deg)`: unit vector `(cos θ, −sin θ)` in the vertical plane (0° = forward, positive = downward).

### 4.4 `droplets/distributions.py`
- **Lognormal (unimodal / bimodal components):** `D = exp(N(ln GM, ln GSD))`. GM and GSD from S3.
- **Bimodal:** mixture of two lognormals with weight `w` (default 0.5), then report the overall median. **The overall median must land in 60–90 µm** (check V-DROP-01). If the 0.5 weight does not satisfy this, tune `w` (document it as fitted) so the mixture reproduces the paper's overall GM of 74.4 µm. Record the fitted `w` and why.
- **Pareto (`Ne(D) = B/D²`, 1–1000 µm):** pdf ∝ D⁻² on [Dmin, Dmax]. Inverse-CDF sampler:
  `D = 1 / ( 1/Dmin − u · (1/Dmin − 1/Dmax) )`, `u ~ U(0,1)`.
- **`han_bimodal`:** same as bimodal using S3 numbers; cross-read S10's parameters for sanity only.
- **Droplet velocity (modelling choice, calibrate to S3 summary stats):**
  `v_i = v_air(t_emit) · f(d_i) · (1 + ε_i)`, where `f(d) = 1 / (1 + (d/d50)^k)` (small droplets track air; large ones are slower/ballistic), `ε ~ N(0, σ)`. Choose `d50`, `k`, `σ` by `scipy.optimize` so that: subject-mean velocity 2.0–5.4 m/s, < 10 % above 8 m/s, average per-sneeze maximum ≈ 16.5 m/s. Record the fitted values with `provenance: calibrated`. Droplet spread half-angle: sample so that the mean full cone ≈ 100°, kept SEPARATE from the 15° airflow cone.
- `droplet_stats()` returns median, p10, p90, mean, class fractions (<5, 5–100, >100 µm).

### 4.5 `droplets/formation.py`
Docstrings and constants only. Describe sheet → ligament → droplet breakup (S4), define Weber and Reynolds numbers, state the Dimotakis velocity relation as given in S4. Set `FORMATION_MODEL = "empirical_distribution"`. Do not simulate breakup.

### 4.6 `puff/bourouiba.py`
This is the part you must take from the paper, not from memory.
- Outputs per time grid: `centre_m` (zc), `radius_m` (R), `max_extent_m` (zmax).
- Given in the Brief: `R = α(zc − zinj + zvo)` and `zmax = zc + α(zc − zinj + zvo)`; α = 0.24, C = 0.22, `t_vo = 0.002 s`, `z_vo = 0.26 m`, `t_inj = 0.085 s`, `z_inj = 0.33 m`.
- **The equation for `zc(t)` is NOT written out in the Brief.** Open S5 and S6, find the puff-phase equation for the cloud-centre position (a self-similar puff law in `t` with the virtual-origin offsets, and the drag parameter C), and implement it exactly. Write the equation number and source in the function docstring.
- Phases: ejection 0–150 ms (jet-like), puff phase after 150 ms.
- **Validation of this module (mandatory):** reproduce the cloud trajectory the paper reports for its calibration case (1 L, 20 m/s) within 20 %. Put the comparison in `notebooks/03_validation_puff.ipynb` and record the numbers in `docs/VALIDATION.md`.
- If you cannot find the equation: STOP this module, implement a clearly labelled placeholder (`provenance: placeholder`), make `sneezelab validate` FAIL V-PUFF-03 with message "puff equation unverified", and report it. Never invent a `zc(t)` and present it as Bourouiba's.
- Every output carries the warning: **`zmax` is a lower bound for the farthest extent, not a maximum.**

### 4.7 `puff/evaporation.py`
- D² law: `D² = D0² − k'·t`, floor at nucleus diameter `D_nv = D0 · ψ0^(1/3)`, `ψ0 = 0.01`.
- `k'(RH)`: Brief gives dry `2.5e-7` and humid `1.0e-9` m²/s. **Verify both against S6** (these are unverified). Interpolate log-linearly in RH between a dry anchor and a humid anchor (suggest 20 % and 80 %; document as simplified, `provenance: heuristic`), clamp outside.
- Required behaviour: dry airborne fraction > humid at 1 s and 10 s (V-PUFF-04). The paper reports >4× more airborne nuclei in dry conditions; your model need only show the correct direction and report the ratio it gets. Do not tune to force exactly 4×; report honestly.

### 4.8 `puff/fallout.py`
- Settling speed (Stokes + Cunningham): `v_s = ρp · g · d² · Cc / (18 μ)`, `ρp = 1000 kg/m³` (use ρ of the shrunk droplet), `μ = 1.81e-5 Pa·s`, `g = 9.81`, `Cc = 1 + Kn(1.257 + 0.4·exp(−1.1/Kn))`, `Kn = 2λ/d`, `λ = 0.0665 µm`.
- Discrete fallout (S5): a droplet leaves the cloud when `v_s ≥` local cloud speed (`d zc/dt`), thereafter it falls and is counted as deposited once it reaches the floor (use room height or 1.7 m default source height).
- Continuous fallout = TODO v2.

### 4.9 `puff/room.py`
- `ventilation_decay(ACH, t) = exp(−ACH · t / 3600)`.
- `wind_advection(speed, direction, t)` = `speed · t` along direction (add to cloud centre).
- Wall hit: if cloud extent ≥ distance to wall, stop growth and mark deposited.
- Default environment = open space.

### 4.10 `scenarios/`
- Masks: multipliers from Brief §9. Label everywhere: **scenario multipliers, not filtration efficiency**.
- Head angle: range × cos(angle) interpolation; "head bent" preset gives area × 0.75 (S7).
- Presets: the 8 in Brief §10.2 as YAML in `scenarios/presets/`, each loadable by name.

### 4.11 `simulation/`
- `simulate(input|preset, seed)`: reflex → airflow → droplets → puff → evaporation → fallout → room → mask/head modifiers → `SneezeResult`.
- **Definition of "range" (document in `VALIDATION.md`):** for one sneeze, `range_m` = the maximum over time of `zmax(t)` while at least 1 % of droplets are still airborne, truncated at a wall. State this clearly; it is a modelling choice.
- **Airborne fraction:** share of the emitted droplets (by count) not yet fallen out, on a time grid 0–30 s.
- `monte_carlo(input, n)`: loop with child seeds (`np.random.SeedSequence(seed).spawn(n)`), return p10/p50/p90/p95 plus optional samples.
- `results.py` must attach `credits`, `parameter_versions`, `warnings`, the disclaimer and the zmax lower-bound note.

### 4.12 `export/`
- One `build_credits_block()` function used by every exporter (single source of truth).
- Unity/Unreal/Godot: same schema as Brief §10.3; Unreal adds `niagara_hints`, Godot adds `gpuparticles3d_hints`. Pure JSON, no engine SDKs.
- An exporter must **refuse** to write if the credits block is missing (raise an error).

### 4.13 `validation/checks.py`, `cli/`, `demo/`
- Implement every check in Brief §15 (IDs V-AIR-01 … V-LIC-04). Each returns `{id, status, expected, actual, message}`. `sneezelab validate` exits non-zero on any FAIL; WARN is logged, not fatal.
- CLI: `click` or `argparse`; `--help` shows motto + credits + ethical-use line + disclaimer.
- Demo: Streamlit; footer carries motto, "Snashco LLC", disclaimer, ethical-use line.

---

## 5. Build Order (Follow Exactly)

| Step | Work | Done when |
| --- | --- | --- |
| 0 | Env check (Sec. 2); `git init`; copy documents in (Sec. 9); `pyproject.toml`, `.gitignore`, CI | `pytest` runs (even if empty) |
| 1 | Source notes S1, S3, S5, S6, S7 (Sec. 3) | `docs/source-notes/` filled, mismatches in `DECISIONS.md` |
| 2 | Parameter YAML + registry | `sneezelab param list` works; `validate_all()` clean |
| 3 | Pydantic models (Brief §4) | schema tests pass |
| 4 | Airflow (4.2–4.3) + tests + Notebook 01 | V-AIR-01…06 pass |
| 5 | Droplets (4.4–4.5) + tests + Notebook 02 | V-DROP-01…04 pass |
| 6 | Puff, evaporation, fallout, room (4.6–4.9) + Notebooks 03, 04 | V-PUFF-01…05 pass or are honestly FAIL-reported |
| 7 | Reflex + simulation + Monte Carlo (4.11) | V-REPRO-01 passes |
| 8 | Masks, head angle, 8 presets + Notebook 05 | V-MASK-01, V-HEAD-01 pass |
| 9 | Export, CLI, demo, Notebook 06 | V-SCHEMA-01, V-LIC-01…04 pass |
| 10 | Docs polish, CHANGELOG, tag v0.1.0 | Core Definition §11 checklist all ticked |

Commit after each step. Write `STATUS.md` after each step (Section 7).

**Rule: validation before visuals.** Do not touch `export/` or `demo/` until steps 4–8 pass.

---

## 6. Repo Bootstrap

`pyproject.toml` (minimum):

```toml
[build-system]
requires = ["setuptools>=68"]
build-backend = "setuptools.build_meta"

[project]
name = "sneezelab"
version = "0.1.0"
description = "SneezeLab: open, validated sneeze mechanics model. Saving the World with each Sneeze."
requires-python = ">=3.10"
license = { file = "LICENSE-CODE" }
authors = [{ name = "Tanaka Zinyengere", email = "" }]
dependencies = ["numpy", "scipy", "pydantic>=2", "pyyaml", "click"]

[project.optional-dependencies]
dev = ["pytest", "pytest-cov", "ruff", "mypy", "jsonschema", "matplotlib", "jupyter", "nbconvert"]
demo = ["streamlit"]

[project.scripts]
sneezelab = "sneezelab.cli.main:main"

[tool.setuptools.package-data]
sneezelab = ["parameters/data/*.yaml", "scenarios/presets/*.yaml"]
```

`.gitignore`: `__pycache__/`, `.venv/`, `*.egg-info/`, `.ipynb_checkpoints/`, `.pytest_cache/`, `.mypy_cache/`, `.ruff_cache/`, `dist/`, `build/`.

CI (`.github/workflows/ci.yml`): checkout → setup-python 3.10/3.12 → `pip install -e .[dev]` → `ruff check` → `mypy sneezelab` → `pytest --cov` → `sneezelab validate`.

---

## 7. Status Report Format (After Every Step)

Write to `STATUS.md` and print at the end of your turn:

```
STEP: <n> <name>
DONE: <bullets>
VALIDATION: <ID: PASS/WARN/FAIL, expected vs actual>
PARAMETERS VERIFIED: <x of y>   UNVERIFIED: <list>
MISMATCHES WITH DOCS: <list or none>
BLOCKED / NEED OWNER: <list or none>
NEXT: <step>
```

Be honest. A FAIL reported clearly is a good result; a hidden FAIL is the worst result.

---

## 8. Decision Rules (So You Never Need To Ask)

| Situation | Do this |
| --- | --- |
| Number differs between paper and doc | Paper wins. Log in `DECISIONS.md`. |
| Paper not reachable | Use doc value, `source_verified: false`, WARN, report. |
| Equation not findable | Placeholder + FAIL the related check + report. Never invent. |
| A check can't be met without fudging | Report FAIL with actual numbers. Don't rescale/tune to force a pass, except where this Playbook says to calibrate (4.4 bimodal weight, droplet-velocity rule). |
| Feature is in Core Definition §10 "v2" | Don't build. Add a TODO in docs. |
| Temptation to add health/diagnosis/audio | No. Never in v1. |
| Temptation to use MIT / weaken Ethical Addendum / drop credits | No. See Brief §2 and §20. |
| Need GPL code (OpenFOAM, Basilisk, Holzmann) | Don't copy. Depend externally in v2, or reimplement from the papers' equations. |
| Owner decision genuinely needed (logo, GPL upgrade, contact email, PyPI name taken) | List under BLOCKED / NEED OWNER and continue with everything else. |
| Sampling anywhere | `rng` passed in, seeded, no globals. |
| Any output number | Must come with uncertainty (percentiles) and a label for what velocity/extent it is. |

---

## 9. Files To Copy Into The Repo Root Exactly As Provided

`README.md`, `LICENSE-CODE`, `LICENSE-DATA`, `LICENSE-DOCS`, `LICENSE-ETHICAL-USE.md`, `TRADEMARK.md`, `COMMERCIAL-LICENSE.md`, `NOTICE`, `CITATION.cff`, `CONTRIBUTING.md`, `CHANGELOG.md`.
Into `docs/`: `LICENSING.md`, `ARCHITECTURE.md`, `PARAMETERS.md` (regenerate from YAML once built), `VALIDATION.md` (fill actuals), `GAMES.md`.

- `LICENSE-DATA` and `LICENSE-DOCS` end with a placeholder. Append the **unmodified** CC BY 4.0 legal code from https://creativecommons.org/licenses/by/4.0/legalcode.txt below the marked line. Never edit the legal text. If offline, leave the placeholder and report it.
- Add the `.py` header (Brief §2.3) to every Python file; add the YAML header to every parameter file. A script `scripts/add_headers.py` is fine.
- `tests/test_licensing.py` must: assert all licence files exist; assert every `.py` and parameter YAML has the header; assert every export contains the full credits block, motto and `ethical_use`; assert README, CLI help and demo footer contain motto + "Snashco LLC" + disclaimer.

---

## 10. Definition Of Done (v0.1.0)

Everything in Core Definition §11 and Brief §19, plus:
- `docs/source-notes/` exists with S1, S3, S5, S6, S7 at minimum
- `DECISIONS.md` lists every paper-vs-doc mismatch (or says "none found")
- `docs/VALIDATION.md` has actual numbers, not just expectations
- Every FAIL/WARN is explained in the final status report

*Saving the World with each Sneeze.*
Copyright (c) 2026 Tanaka Zinyengere and Snashco LLC
