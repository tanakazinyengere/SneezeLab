# SneezeLab Validation

*Saving the World with each Sneeze.* Copyright (c) 2026 Tanaka Zinyengere and Snashco LLC

> The build agent fills the **Actual** column from `sneezelab validate --verbose`. Do not leave expectations in place of results. A reported FAIL is acceptable; a hidden one is not.

## Checks (CI fails on any FAIL; WARN is logged)

| ID | Check | Expected | Actual | Status |
| --- | --- | --- | --- | --- |
| V-AIR-01 | Default peak velocity | 15.9 ± 0.5 m/s | | |
| V-AIR-02 | Default duration | 430 ± 20 ms | | |
| V-AIR-03 | Peak time | 20 ± 5 ms | | |
| V-AIR-04 | Vertical angle | 15.1 ± 1° | | |
| V-AIR-05 | Horizontal angle | 15.4 ± 1° | | |
| V-AIR-06 | Sampled peak velocity | 95 % within 9.88–23.5 m/s | | |
| V-DROP-01 | Han bimodal median | 60–90 µm | | |
| V-DROP-02 | Han unimodal median | 300–420 µm | | |
| V-DROP-03 | Fraction above 8 m/s | < 15 % (target < 10 %) | | |
| V-DROP-04 | Droplet spread | ~100° cone, not 15° | | |
| V-PUFF-01 | Centre monotonic, 0–2 s | True | | |
| V-PUFF-02 | Radius monotonic, 0–2 s | True | | |
| V-PUFF-03 | zmax treated as lower bound | Documented in every output; puff equation verified | | |
| V-PUFF-04 | Dry > humid airborne at 1 s and 10 s | True (report ratio) | | |
| V-PUFF-05 | Evaporation | D falls, stops at D_nv | | |
| V-MASK-01 | Surgical mask range | 0.35–0.55 × baseline | | |
| V-HEAD-01 | Head bend area | 0.65–0.85 × baseline | | |
| V-REPRO-01 | Same seed, same output | Exact match | | |
| V-SCHEMA-01 | Exports valid | No NaN / inf, schema passes | | |
| V-LIC-01 | Licence files exist | All present | | |
| V-LIC-02 | `.py` headers | Credits + Apache | | |
| V-LIC-03 | Export credits | Credits + motto + ethical_use | | |
| V-LIC-04 | Demo footer | Motto + Snashco LLC + disclaimer | | |

## Modelling choices that affect results (document actual values here)

- Definition of **range**: maximum over time of zmax(t) while at least 1 % of droplets remain airborne, truncated at walls.
- Definition of **duration**: time when velocity falls to 2 % of peak; fitted curve shape `a` = ___
- Implied exhaled volume of default curve: ___ L (check 0.3–2.0 L)
- Bimodal mixture weight fitted to match overall GM 74.4 µm: ___
- Droplet-velocity rule parameters (d50, k, σ): ___
- Evaporation interpolation anchors: ___
- Dry/humid airborne-nuclei ratio achieved: ___ (paper reports > 4×)
- Puff trajectory vs paper's calibration case: ___ % difference (target ≤ 20 %)

## What is extrapolated (must carry a warning)

- Children, elderly, people with respiratory conditions (`child_sneeze` is extrapolated, not validated)
- Velocities outside 5–30 m/s, humidity outside 10–90 %, temperature outside 15–30 °C
- Wind above 5 m/s
- Mask and hand multipliers (scenario fits, not measured filtration)
- Bout interaction (v1 uses two independent puffs)

## Known limits

- Reduced-order model, not CFD.
- Droplet formation is an empirical distribution, not simulated breakup.
- Studies are small (Han 2021: 10 subjects). Parameter uncertainty is real; outputs are distributions for that reason.
- Method matters: PIV air velocity, droplet tracking velocity and shadowgraph plume-front velocity are different quantities.
