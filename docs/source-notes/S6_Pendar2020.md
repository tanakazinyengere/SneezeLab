# Source Note S6 — Pendar & Pascoa 2020 (Masks, Head Angle, Interventions)

**Full citation:** Pendar, M.-H., & Pascoa, J. C. "Numerical modeling of the distribution of virus carrying saliva droplets during sneeze and cough." *Physics of Fluids* (2020). PMCID: PMC8726427.

**What the paper measures/models (OpenFOAM Eulerian-Lagrangian):**
- Scenario multipliers for range reduction with various interventions
- Edge leakage effects on lateral spread
- Head bent down: contamination area ~0.75× baseline, range ~0.85× baseline
- Safe distance estimate: ~4 m under their setup

**What SneezeLab uses directly (from paper):**
- `cloth_range`: 0.55× multiplier
- `cloth_spread`: 1.8× multiplier (edge leakage increases lateral spread)
- `cloth_leak`: 0.25 fraction
- `surgical_range`: 0.45× multiplier
- `surgical_spread`: 1.6× multiplier
- `surgical_leak`: 0.15 fraction
- `n95_range`: 0.30× multiplier
- `n95_spread`: 1.4× multiplier
- `n95_leak`: 0.05 fraction
- `hand_range`: 0.50× multiplier
- `hand_direction_down`: 30°
- `hand_leak`: 0.30 fraction
- `elbow_range`: 0.55× multiplier
- `elbow_direction_down`: 45°
- `elbow_leak`: 0.20 fraction
- `head_bent_area`: 0.75× multiplier
- `head_bent_range`: 0.85× multiplier
- `head_bent_angle`: 45°
- `germane_safe_distance`: 4.0 m

**What SneezeLab fits/assumes (not in paper):**
- `tissue_range`: 0.25× multiplier (no measured tissue data, scenario multiplier only)
  - Warning: "No measured tissue data. Scenario multiplier only."
- All mask/hand/elbow multipliers are **scenario multipliers from OpenFOAM**, NOT measured filtration efficiencies
  - Warning on each: "Scenario multiplier, not a filtration efficiency."

**Validation checks that trace to this paper:**
- V-MASK-01: surgical mask range 0.35–0.55× baseline (actual 0.450×)
- V-HEAD-01: head bend area 0.65–0.85× baseline (actual 0.722×)