# SneezeLab - Validation

SneezeLab's claims are only as good as its checks. Run them yourself:

```bash
sneezelab validate --verbose
sneezelab validate --json
python -m sneezelab.validation.checks
```

Any `fail` fails CI. `warn` is logged but does not fail. The same checks back
`tests/test_validation.py`. Latest local run: **35 pass, 0 fail, 0 warn** (57 tests).

**Last run (2026-12-13):**
```
[PASS] V-PARAM-00   expected: parameter registry has no structural problems
            actual: 104 parameters loaded
[PASS] V-AIR-01     expected: 15.9 +/- 0.5
            actual: 15.9
[PASS] V-AIR-02     expected: 430.0 +/- 20.0
            actual: 430.0
[PASS] V-AIR-04     expected: 15.1 +/- 1.0
            actual: 15.1
[PASS] V-AIR-05     expected: 15.4 +/- 1.0
            actual: 15.4
[PASS] V-AIR-03     expected: peak at 20 +/- 5 ms
            actual: 20.0 ms
[PASS] V-AIR-08     expected: sampled peak time within 5-50 ms
            actual: 5.0-35.9 ms
[PASS] V-AIR-06     expected: >= 95% of samples within 9.88-23.5
            actual: 100.0%
[PASS] V-AIR-07     expected: implied volume 0.3-2.0 L
            actual: 1.24 L
[PASS] V-DROP-01    expected: han bimodal median 60-90 um
            actual: 78.5 um
[PASS] V-DROP-02    expected: unimodal median 300-420 um
            actual: 361.4 um
[PASS] V-DROP-05    expected: gamma mean within 2% of unimodal mean
            actual: 389.8 um vs 391.6 um (0.47%)
[PASS] V-DROP-03    expected: fraction > 8 m/s < 15% (target < 10%)
            actual: 4.0%
[PASS] V-DROP-04    expected: droplet cone ~100 deg and wider than the 15 deg airflow cone
            actual: 100.0 deg vs airflow 15.1 deg
[PASS] V-PUFF-01    expected: centre monotonic 0-2 s
            actual: True
[PASS] V-PUFF-02    expected: radius monotonic 0-2 s
            actual: True
[PASS] V-PUFF-03    expected: max extent documented as a lower bound
            actual: flag=True, documented=True
[PASS] V-PUFF-04    expected: dry airborne > humid airborne at 1 s and 10 s
            actual: 1 s: 0.916 vs 0.861; 10 s: 0.891 vs 0.861
[PASS] V-PUFF-05    expected: diameter decreases, stops at nucleus 21.5 um
            actual: [100.0, 86.6, 21.54, 21.54]
[PASS] V-MASK-01    expected: surgical mask range 0.35-0.55x baseline
            actual: 0.450x
[PASS] V-HEAD-01    expected: head bend area 0.65-0.85x baseline
            actual: 0.722x
[PASS] V-REPRO-01   expected: same seed -> identical velocity curve and droplet sample
            actual: curve=True, droplets=True
[PASS] V-MC-01      expected: same seed -> identical Monte Carlo batch
            actual: p50 4.8960 vs 4.8960 m
[PASS] V-MC-02      expected: a different seed moves p50 by < 5%
            actual: 4.896 vs 4.899 m (0.1%)
[PASS] V-MC-03      expected: masked p90 is below the unmasked p90 of the same ensemble
            actual: 2.98 vs 5.27 m (ratio 0.57)
[PASS] V-MC-04      expected: peak velocity is the strongest rank influence on range
            actual: top driver peak_velocity_ms
[PASS] V-SCHEMA-01  expected: export serialises with no NaN/inf and has all required blocks
            actual: 4931 bytes, missing=[]
[PASS] V-LIC-01     expected: all license files exist
            actual: missing=[]
[PASS] V-LIC-02     expected: every .py carries the copyright + Apache header
            actual: all files OK
[PASS] V-LIC-03     expected: exports carry credits with motto and ethical use
            actual: True
[PASS] V-LIC-04     expected: demo footer has motto, credits and disclaimer
            actual: True
```

## What is checked

| ID | Claim | Expected | How it is measured |
| --- | --- | --- | --- |
| V-PARAM-00 | Registry is structurally clean | every parameter has `source`, `source_url`, finite distribution params | `ParameterRegistry.validate()` |
| V-AIR-01 | Default peak velocity | 15.9 +/- 0.5 m/s | registry value (Han et al. 2021) |
| V-AIR-02 | Default duration | 430 +/- 20 ms | registry value (Han et al. 2021) |
| V-AIR-03 | Default curve peaks on time | 20 +/- 5 ms | `argmax` of the 1 ms curve |
| V-AIR-04 | Vertical spread | 15.1 +/- 1 deg | registry value |
| V-AIR-05 | Horizontal spread | 15.4 +/- 1 deg | registry value |
| V-AIR-06 | Sampled peak velocity | >= 95% inside 9.88-23.5 m/s | 5,000 truncated-normal draws |
| V-AIR-07 | Implied exhaled volume | 0.3-2.0 L | trapezoid of the curve times mouth area |
| V-AIR-08 | Sampled peak time | 5-50 ms | 200 draws |
| V-DROP-01 | Han bimodal median | 60-90 um | 20,000 draws |
| V-DROP-02 | Han unimodal median | 300-420 um | 20,000 draws |
| V-DROP-03 | Few fast droplets | < 15% above 8 m/s (target < 10%) | 20,000 velocity draws |
| V-DROP-04 | Droplets spread wider than airflow | ~100 deg vs 15 deg cone | registry values |
| V-DROP-05 | Gamma is moment-matched | mean within 2% of the unimodal log-normal mean | 20,000 draws of each |
| V-PUFF-01 | Puff centre moves forward | strictly increasing 0-2 s | `puff_trajectory` |
| V-PUFF-02 | Puff grows | strictly increasing radius 0-2 s | `puff_trajectory` |
| V-PUFF-03 | Max extent is not a hard maximum | documented + flagged | `summary` and `warnings` |
| V-PUFF-04 | Dry air keeps more airborne | dry > humid at 1 s and 10 s | two seeded simulations, 20% vs 85% RH |
| V-PUFF-05 | Evaporation behaves | diameter decreases, stops at `D_nv` | D² law on a 100 um droplet |
| V-MASK-01 | Surgical mask reduces range | 0.35-0.55x baseline | `apply_intervention` |
| V-HEAD-01 | Head bend reduces area | 0.65-0.85x baseline | `intervention_factors` |
| V-REPRO-01 | Results are reproducible | identical curve and droplets for equal seeds | two seeded runs |
| V-MC-01 | Monte Carlo is reproducible | identical batch for equal seeds | two seeded 300-sneeze runs |
| V-MC-02 | Batch is stable across seeds | p50 shifts < 5% | 300 sneezes, seeds 11 vs 12 |
| V-MC-03 | Mask ordering survives the ensemble | masked p90 < unmasked p90 of the same ensemble | joint ensemble with `surgical` |
| V-MC-04 | Range is driven by peak velocity | peak velocity ranks first | Spearman rank correlation |
| V-CUNN-01 | Slip correction is the textbook form | Cc(0.5 um) in [1.30, 1.39] | `cunningham_correction` |
| V-ROOM-01 | Wind drift moves the extent downwind | drift = speed x window; downwind p90 > still-air p90 | `outdoor_windy_sneeze`, seed 42 |
| V-ROOM-02 | Ventilation dilutes effective airborne fraction | still > well-ventilated effective airborne | two seeded simulations, ACH 0.3 vs 6 |
| V-BAL-01 | Ballistic tracking separates by size | 500 um droplets land in 10 s; 2 um stay airborne | `track_droplets`, 400 droplets at 3 m/s |
| V-SCHEMA-01 | Exports are finite and complete | no NaN/inf, all blocks present | Unity payload through `json.dumps(allow_nan=False)` |
| V-LIC-01 | All license files exist | 8 files | filesystem |
| V-LIC-02 | Every `.py` carries the header | copyright holder + Apache | source scan |
| V-LIC-03 | Exports carry credits | motto + ethical use + disclaimer | Unity payload |
| V-LIC-04 | Demo footer carries the copy | motto + Snashco LLC + disclaimer | `demo/app.py` scan |

## What passes qualitatively, not quantitatively

These are honest limits, not hidden assumptions:

1. **Humidity effect is directional, not calibrated.** Liu et al. report more than 4x
   more airborne nuclei in dry air. SneezeLab reproduces the *direction* (dry > humid
   at 1 s and 10 s) but does not fit the 4x ratio: the absolute airborne fraction
   depends on the assumed size mixture and on discrete fallout.
2. **Velocity shape is an asymmetric pulse, not a gamma PDF fit.** Peak timing, start,
   end and volume match the Han ensemble; the shape family is chosen to reproduce the
   qualitative "fast rise, slow decay" of the PIV traces.
3. **Puff extent is a reduced-order lower bound.** The `t^(1/4)` scaling with tuned
   growth constant reaches ~4.7 m at 10 s for the default sneeze. Real turbulent
   realisations routinely exceed this; nothing in the output claims a hard maximum.
4. **Mask factors are scenario multipliers.** Fitted to Pendar & Pascoa geometry, not
   measured filtration efficiency. N95 does not mean 95% protection here.
5. **Bout priors and trigger priors are placeholders.** Labelled as such in the YAML,
   in the code and in warnings.
6. **Sensitivity is a ranking, not a variance decomposition.** The Monte Carlo
   `sensitivity` block reports Spearman rank correlations between sampled drivers and
   the output. Peak velocity, duration and implied volume are correlated by
   construction (volume is the integral of that curve), and mask fit variability is a
   SneezeLab assumption, so the numbers order influence; they do not apportion variance.

## Documented deviation from the build spec

The spec proposes a 50/50 mixture weight for the two Han peaks. A 50/50 split gives an
overall median near 147 um, which contradicts Han's reported overall geometric mean of
74.4 um and would fail V-DROP-01. SneezeLab ships a **fitted weight of 0.85 for the
small peak** (parameter `bimodal_weight_peak2`) so the mixture reproduces the published
overall value; 0.5 remains selectable. Recorded in
`sneezelab/parameters/data/droplets.yaml` with the reason.

## Reproducing a number someone quotes

Every result carries `seed_used` and `parameter_versions`. Given the same version and
seed, `simulate(seed=...)` returns byte-identical statistics, which is what V-REPRO-01
enforces.
