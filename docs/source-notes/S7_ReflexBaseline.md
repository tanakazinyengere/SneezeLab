# Source Note S7 — Reflex & Baseline Parameters

## Hansen & Mygind 2002 (Baseline Daily Sneezes)

**Full citation:** Hansen, J. G., & Mygind, N. "Sneezing and nasal secretion in the common cold." *Rhinology* (2002). PMID: 12012947.

**What the paper measures:**
- Diary study (not acoustic) of 80 people
- >95% had <4 sneezes + nose blows per day
- Used as upper bound for baseline daily sneezes

**What SneezeLab uses directly (from paper):**
- `baseline_daily_sneezes`: 4.0 count/day (upper bound)

## Heuristic Priors (Reflex Layer) — NOT CLINICAL DATA

**Source:** SneezeLab design — all explicitly labelled as heuristic placeholders needing validation data.

**Trigger probabilities (per stimulus):**
- `trigger_dust`: 0.35
- `trigger_pollen`: 0.45
- `trigger_smoke`: 0.55
- `trigger_capsaicin`: 0.80
- `trigger_cold_air`: 0.25
- `trigger_bright_light`: 0.20 (photic sneeze reflex)
- `trigger_allergen`: 0.60
- `trigger_infection`: 0.50
- `trigger_unknown`: 0.15
- `trigger_custom`: 0.30

**Design constraints:**
- `probability_cap`: 0.95 (reflex layer must never claim certainty)
- `probability_floor`: 0.02

**Bout distribution (placeholder priors):**
- `bout_p_single`: 0.55
- `bout_p_double`: 0.30
- `bout_p_triple`: 0.10
- `bout_p_quad`: 0.05 (4+ sneezes)

**Inter-sneeze interval:**
- `inter_sneeze_median`: 1.2 s (lognormal, sigma=0.5, range 0.3–5.0 s)

**Sensitivity factor:**
- `sensitivity_factor_offset`: 0.5 (multiplier 0.5 + sensitivity keeps low-sensitivity person possible, never zero)

**Warnings on ALL reflex parameters:**
- "Placeholder prior, not a clinical probability."
- "Placeholder prior, not a published distribution."
- "HEURISTIC, NOT CLINICAL" — documented in reflex.yaml header and every parameter

**Validation:**
- No validation checks for reflex layer (explicitly excluded from validation as placeholders)
- V-REPRO-01 covers reproducibility of the reflex sampling given a seed