# DECISIONS.md — Paper-vs-Doc Mismatches and Design Choices

This file documents every place where SneezeLab's implementation diverges from the cited papers, or where a design choice was made that is not directly supported by a citation. Each entry links to the parameter(s) and validation check(s) affected.

---

## 1. Airflow Velocity Curve Shape (Han et al. 2021)

**Paper:** Han et al. 2021 shows a qualitative gamma-like shape (fast rise, slow decay) but does not publish the functional form or coefficients.

**SneezeLab choice:** Quadratic rise (power=2) to peak at 20 ms, then exponential decay with time constant = (duration - peak_time) / 4, so velocity at end ≈ 2% of peak.

**Parameters:** `rise_power` (2.0), `decay_quarters` (4.0)

**Validation:** V-AIR-03 (peak at 20±5 ms), V-AIR-02 (duration 430±20 ms)

**Why:** The paper only shows a figure. A simple parametric form enables sampling and sensitivity analysis. The decay_quarters=4 is chosen so the curve naturally decays to near-zero by the reported duration.

---

## 2. Mouth Height (Han et al. 2021)

**Paper:** Reports mouth width (male 47 mm, female 39 mm). Does not report mouth height.

**SneezeLab choice:** Ellipse assumption — mouth half-height = 0.5 × half-width.

**Parameter:** `mouth_height_ratio` = 0.5

**Validation:** Affects implied volume (V-AIR-07: 1.24 L within 0.3–2.0 L)

**Why:** Needed to compute cross-sectional area for volume integration. Documented as assumption with warning.

---

## 3. Exhaled Volume (Liu et al. 2021, not Han et al. 2021)

**Paper:** Han et al. 2021 does not report exhaled volume. Liu et al. 2021 uses 1 L exhalation for their sneeze model.

**SneezeLab choice:** `exhaled_volume` = 1.0 L (from Liu et al. 2021), range 0.3–2.0 L.

**Parameter:** `exhaled_volume`

**Validation:** V-AIR-07 (implied volume 0.3–2.0 L, actual 1.24 L)

**Why:** Volume is needed to check mass conservation. Using Liu's value keeps the two papers consistent.

---

## 4. Droplet Velocity Distribution Range Extension (Han et al. 2021)

**Paper:** Han et al. 2021 PTV: median 3.0 m/s, range 2.0–5.4 m/s (35 sneezes, 4 subjects).

**SneezeLab choice:** Lognormal with median 3.0, sigma=0.55, but extended sampling range 0.1–18.0 m/s to allow rare fast droplets.

**Parameter:** `droplet_velocity_median` (3.0), distribution_params `{sigma: 0.55, low: 0.1, high: 18.0}`

**Validation:** V-DROP-03 (fraction > 8 m/s < 15%, actual 3.6%)

**Why:** The paper's 5.4 m/s max is from a small sample (n=35). Extending the tail allows the model to produce the rare fast droplets that the paper notes exist (<10% exceed 8 m/s).

---

## 5. Bimodal Mixture Weight (Han et al. 2013)

**Paper:** Han et al. 2013 reports bimodal peaks (GM 386.2 and 72.0 µm) and overall GM 74.4 µm / GSD 1.7, but does not report the mixture weight.

**SneezeLab choice:** Fit weight of small peak = 0.85 to reproduce the reported overall GM and GSD.

**Parameter:** `bimodal_weight_peak2` = 0.85

**Warning:** "Mixture weight is a fitted parameter, not a published value."

**Validation:** V-DROP-01 (bimodal median 60–90 µm, actual 78.5 µm)

**Why:** Without the weight, the bimodal distribution cannot be sampled. The fit reproduces the paper's summary statistics.

---

## 6. Puff Growth Coefficient k4 (Liu et al. 2021 / Bourouiba 2014)

**Paper:** Liu et al. 2021 cites Bourouiba 2014 t^(1/4) scaling but does not report the coefficient k4 for a sneeze.

**SneezeLab choice:** `growth_k4` = 27.7 m⁴/s, tuned so the puff reaches ~2.7 m at 2 s for the default sneeze.

**Warning:** "Reduced-order fit. Treat trajectory as an estimate, not a prediction."

**Validation:** V-PUFF-01, V-PUFF-02 (monotonic centre/radius), V-PUFF-03 (max extent documented as lower bound)

**Why:** The t^(1/4) law needs a coefficient. This is a one-time calibration to the default sneeze, not a universal constant.

---

## 7. Virtual Origin Parameters (Liu et al. 2021)

**Paper:** Liu et al. 2021 reports virtual_origin_time = 0.002 s and virtual_origin_distance = 0.26 m as **one calibration** for their specific case.

**SneezeLab choice:** Uses these values directly but documents them as "one calibration, not a universal constant."

**Parameters:** `virtual_origin_time`, `virtual_origin_distance`

**Why:** These are specific to the Liu et al. setup. The warning prevents misuse as universal constants.

---

## 8. Mask/Intervention Multipliers (Pendar & Pascoa 2020)

**Paper:** Pendar & Pascoa 2020 reports OpenFOAM scenario multipliers for range reduction and lateral spread increase.

**SneezeLab choice:** Uses these as **scenario multipliers**, NOT as filtration efficiencies.

**Parameters:** All `*_range`, `*_spread`, `*_leak` in interventions.yaml

**Warnings on each:** "Scenario multiplier, not a filtration efficiency." / "Scenario multiplier, NOT a 95% protection claim."

**Validation:** V-MASK-01 (surgical 0.35–0.55×, actual 0.450×), V-HEAD-01 (head bend area 0.65–0.85×, actual 0.722×)

**Why:** The paper's multipliers come from a specific CFD setup. They do not translate to real-world filtration efficiency. The warnings are explicit.

---

## 9. Tissue Multiplier (No Paper)

**Paper:** None. Pendar & Pascoa 2020 does not model tissue.

**SneezeLab choice:** `tissue_range` = 0.25× multiplier (scenario only).

**Warning:** "No measured tissue data. Scenario multiplier only."

**Why:** Users asked for a tissue option. This is a placeholder scenario with explicit warning.

---

## 10. Reflex Layer — All Heuristic (No Clinical Data)

**Paper:** None. The reflex layer has no clinical validation data.

**SneezeLab choice:** All trigger probabilities and bout priors are **heuristic placeholders**, explicitly labelled as such.

**Parameters:** All in reflex.yaml

**Warnings on each:** "Placeholder prior, not a clinical probability." / "Placeholder prior, not a published distribution."

**Header in reflex.yaml:** "HEURISTIC, NOT CLINICAL. The trigger probabilities and bout priors are placeholders pending validation data. They are never presented as published facts."

**Validation:** No validation checks for reflex layer (explicitly excluded)

**Why:** The reflex layer exists for game/scenario completeness. Every parameter carries a warning. No validation checks exist because there is no ground truth.

---

## 11. Sound Radius (Game Heuristic)

**Paper:** None. No acoustic measurement of sneeze audibility.

**SneezeLab choice:** `sound_radius_base` = 2.0 m, `sound_radius_gain` = 0.55 m/(m/s). Formula: sound_radius = base + gain × peak_velocity.

**Warnings:** "Audible radius is a gameplay heuristic, not a measured acoustic quantity."

**Why:** Needed for game stealth mechanics. Explicitly not physics.

---

## 12. Simulation End Time and Samples (SneezeLab Convention)

**Paper:** None.

**SneezeLab choice:** `simulation_end_time` = 10.0 s, `simulation_samples` = 201.

**Why:** v1 convention. Longer times are extrapolation. Documented as convention.

---

## 13. Humidity Thresholds (SneezeLab Convention)

**Paper:** Liu et al. 2021 studies dry (≤20% RH) and humid (≥90% RH) but does not define "dry" vs "humid" thresholds for general use.

**SneezeLab choice:** `humidity_dry_threshold` = 30% RH, `humidity_humid_threshold` = 60% RH.

**Why:** Practical labelling convention for scenario selection. Documented as SneezeLab convention.

---

## 14. Ventilation ACH Values (SneezeLab Convention)

**Paper:** None.

**SneezeLab choice:** `ach_still`=0.3, `ach_poor`=1.0, `ach_normal`=3.0, `ach_well_ventilated`=6.0, `ach_outdoor`=12.0 air changes/hour.

**Why:** Standard ventilation categories for scenario selection. Documented as SneezeLab convention.

---

## 15. Small/Mid/Large Droplet Splits (Aerosol Convention)

**Paper:** Liu et al. 2021 uses <5 µm as airborne, >100 µm as ballistic.

**SneezeLab choice:** `small_mid_split` = 5 µm, `mid_large_split` = 100 µm.

**Why:** Standard aerosol science conventions. Attributed to Liu et al. 2021 as the source using these conventions.

---

## 16. Droplet size family for the gamma alternative

**Paper:** Han et al. 2013 (unimodal log-normal); Babinsky & Sojka 2002 (gamma drop-size family).

**SneezeLab choice:** `gamma_unimodal` is sampled from Gamma(k = 5.5963, theta = 69.8583 µm), which is moment-matched to the Han unimodal log-normal (mean 390.95 µm, SD 165.26 µm).

**Why:** Gives users a bounded-tail alternative with the same central tendency. The parameters are derived, not published fits, so the registry flags them with a warning.

---

## 17. Monte Carlo draws the whole curve, not one variable

**Paper:** Han et al. 2021 reports a peak velocity, a duration and a peak-time distribution; the volume in Liu et al. 2021 is a stated 1 L, not a measured per-sneeze value.

**SneezeLab choice:** each realisation samples peak velocity, duration and peak time, builds that sneeze's velocity curve, and uses the implied exhaled volume from integrating it against the mouth ellipse. The requested `exhaled_volume_L` still applies to `simulate()` and to `joint=False`.

**Why:** a batch that varied only peak velocity called itself Monte Carlo while holding duration and volume fixed, so the reported spread understated the ensemble and duration never influenced range. The joint ensemble is self-consistent with the single-sneeze warning about implied volume. Cost: default range p90 moves 5.13 -> 5.20 m (+1.4%), which is small because puff growth scales with volume^0.2.

---

## 18. Mask fit variability in the ensemble

**Paper:** Pendar & Pascoa 2020 reports scenario multipliers for cloth, surgical and N95 cases, not a distribution of fit quality.

**SneezeLab choice:** `mask_fit_sigma` = 0.25 (lognormal, multiplicative on the scenario multiplier) is drawn per realisation when a mask is worn. It is labelled a SneezeLab assumption in the YAML and in `MonteCarloResult.warnings`.

**Why:** a single mask number reads as precision the source does not provide. With the spread, masking still reduces p90 (2.98 m vs 5.27 m unmasked) but the batch honestly shows that fit is the dominant uncertainty once a mask is on. This is not a filtration efficiency and does not change the scenario-multiplier framing.

---

## Summary Table

| # | Area | Paper | SneezeLab Choice | Warning? |
|---|------|-------|------------------|----------|
| 1 | Velocity curve shape | Han 2021 (figure only) | Quadratic rise + exp decay | No (fit documented) |
| 2 | Mouth height | Han 2021 (not reported) | Ellipse ratio 0.5 | Yes |
| 3 | Exhaled volume | Han 2021 (not reported) | 1.0 L from Liu 2021 | No (source cited) |
| 4 | Droplet velocity range | Han 2021 (2.0–5.4) | Extended to 0.1–18.0 | No (distribution param) |
| 5 | Bimodal weight | Han 2013 (not reported) | Fitted 0.85 | Yes |
| 6 | Puff k4 | Liu 2021 / Bourouiba (not given) | Tuned 27.7 | Yes |
| 7 | Virtual origin | Liu 2021 (one calibration) | Used directly | Yes |
| 8 | Mask multipliers | Pendar 2020 (scenario) | Used as scenario multipliers | Yes |
| 9 | Tissue multiplier | None | 0.25× placeholder | Yes |
| 10 | Reflex layer | None | All heuristic placeholders | Yes (every param) |
| 11 | Sound radius | None | Game heuristic | Yes |
| 12 | Sim time/samples | None | 10 s / 201 | No (convention) |
| 13 | Humidity thresholds | Liu 2021 (extremes only) | 30%/60% | No (convention) |
| 14 | ACH values | None | Standard categories | No (convention) |
| 15 | Droplet size splits | Liu 2021 (convention) | 5/100 µm | No (convention) |
| 16 | Gamma droplet alternative | Han 2013 + Babinsky 2002 | Moment-matched gamma (k=5.5963) | Yes (derived) |
| 17 | Monte Carlo ensemble | Han 2021 (distributions) | Whole curve per realisation, implied volume | No (sourced sampling) |
| 18 | Mask fit spread | Pendar 2020 (point multipliers) | Lognormal sigma 0.25 on the multiplier | Yes (assumption) |
| 19 | Puff volume in `simulate()` | Han 2021 (curve) | Velocity-curve integral (implied volume), as in joint MC; requested volume kept in summary | No |
| 20 | Room effects in headline outputs | Standard ventilation/wind theory | ACH dilution multiplies airborne fractions; wind drift adds a labelled downwind extent; wall contact flagged, not subtracted | Yes (uniform wind, cube room) |
| 21 | Ballistic droplets | Stokes + Cunningham settling | Exponential-integrator tracking from assumed 1.6 m mouth height; deposition footprint reported beside (not instead of) the cloud model | Yes (assumed mouth height, no turbulence) |