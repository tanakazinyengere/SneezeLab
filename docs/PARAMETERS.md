# SneezeLab Parameters

*Saving the World with each Sneeze.* Copyright (c) 2026 Tanaka Zinyengere and Snashco LLC · Data licence: CC-BY-4.0

> **Status: SEED TABLE — NOT YET VERIFIED.** Values below come from the project brief. The build agent must verify each against its source, set `source_verified`, and regenerate this file from the YAML (`scripts/gen_parameters_md.py`). Where a paper disagrees, the paper wins. Cite both SneezeLab and the original paper.

## Airflow (S1: Han et al. 2021, PIV)

| Parameter | Default | Range | Source |
| --- | --- | --- | --- |
| Peak velocity | 15.9 m/s | 9.88–23.5 | S1 |
| Duration | 430 ms | 123–828 | S1 |
| Peak time | 20 ms | 5–50 | S1 |
| Vertical spread angle (airflow cone) | 15.1° | 10–20 | S1 |
| Horizontal spread angle (airflow cone) | 15.4° | 10–20 | S1 |
| Mouth width (male / female / default) | 4.7 / 3.9 / 4.3 cm | — | S1 |
| Sample | 10 healthy young adults | — | S1 |
| Curve shape | Gamma-like, fast rise, slow decay | — | S1 (shape parameter is a SneezeLab fit) |

## Droplets (S3: Han et al. 2013; S6: Liu et al. 2021)

| Parameter | Default | Source |
| --- | --- | --- |
| Unimodal geometric mean / GSD | 360.1 µm / 1.5 | S3 |
| Bimodal overall GM / GSD | 74.4 µm / 1.7 | S3 |
| Bimodal mode 1 GM / GSD | 386.2 µm / 1.8 | S3 |
| Bimodal mode 2 GM / GSD | 72.0 µm / 1.5 | S3 |
| Mixture weight | 0.5 (fitted, not published) | SneezeLab |
| Pareto Ne(D) = B / D² | B = 0.061 m, 1–1000 µm | S6 |
| Pareto reference case | 1 L exhaled, 20 m/s, 61,650 droplets, 13.2 µL | S6 |
| Droplet mean velocity | 2.0–5.4 m/s | S3 |
| Fraction above 8 m/s | < 10 % | S3 |
| Average max droplet velocity | 16.5 m/s | S3 |
| Droplet spread (cone) | ~100° | S3 |
| Size power law (numerical cough machine) | N(d) ∝ d^-3.32 | S4 |

## Puff, evaporation, fallout (S5, S6)

| Parameter | Default | Source |
| --- | --- | --- |
| Entrainment α | 0.24 | S6 |
| Drag C | 0.22 | S6 |
| Virtual origin t_vo / z_vo | 0.002 s / 0.26 m | S6 (one calibration, not universal) |
| Injection t_inj / z_inj | 0.085 s / 0.33 m | S6 (one calibration) |
| Ejection phase | 0–150 ms | S5 |
| Evaporation k′ dry / humid | 2.5e-7 / 1.0e-9 m²/s | brief — **verify against S6** |
| Non-volatile fraction ψ0 | 1 % | S6 |
| Dry vs humid airborne nuclei | > 4× | S6 |
| Settling | Stokes + Cunningham, ρ 1000 kg/m³, μ 1.81e-5 Pa·s | standard physics |

## Scenarios (S7: Pendar & Pascoa 2020) — scenario multipliers, NOT filtration

| Scenario | Range × | Spread × | Leak / direction |
| --- | --- | --- | --- |
| Cloth | 0.55 | 1.8 | leak 0.25 |
| Surgical | 0.45 | 1.6 | leak 0.15 |
| N95 | 0.30 | 1.4 | leak 0.05 |
| Hand | 0.50 | — | down 30°, leak 0.30 |
| Elbow | 0.55 | — | down 45°, leak 0.20 |
| Head bent | 0.85 (area × 0.75) | — | down 45° |

Published anchor: mask → about 1/3 contamination area, head bend → about 3/4 area. The per-mask multipliers are SneezeLab fits (`provenance: heuristic`).

## Reflex and baseline

| Parameter | Value | Provenance |
| --- | --- | --- |
| Trigger probabilities (capsaicin 0.80 … unknown 0.15) | see Brief §5.1 | heuristic, not clinical |
| Sensitivity factor | 0.5 + sensitivity, clamp 0.02–0.95 | heuristic |
| Bout size 1 / 2 / 3 / 4+ | 55 / 30 / 10 / 5 % | placeholder prior |
| Inter-sneeze interval | lognormal, median 1.2 s, σ 0.5, 0.3–5 s | placeholder prior |
| Frequency baseline | > 95 % had fewer than 4 sneezes + nose blows per day; 80 people, 14 days, diary | S9 (reference only, not a diagnostic threshold) |

## Sources

S1 Han 2021 — https://pmc.ncbi.nlm.nih.gov/articles/PMC8663001/
S2 Tang 2013 — https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0059970
S3 Han 2013 — https://pubmed.ncbi.nlm.nih.gov/24026469/
S4 Pairetti 2021 — https://ar5iv.labs.arxiv.org/html/2101.05662
S5 Bourouiba 2014 — https://dspace.mit.edu/handle/1721.1/101386
S6 Liu 2021 — https://pmc.ncbi.nlm.nih.gov/articles/PMC8110525/
S7 Pendar & Pascoa 2020 — https://pmc.ncbi.nlm.nih.gov/articles/PMC8726427/
S8 Rui 2025 — https://pmc.ncbi.nlm.nih.gov/articles/PMC12098519/
S9 Hansen & Mygind 2002 — https://pubmed.ncbi.nlm.nih.gov/12012947/
