"""Every validation check from SPEC section 15, in one place.

Each check returns pass / fail / warn with expected vs actual, so CI and the CLI can
report exactly what was claimed and what was measured.

# SneezeLab - Copyright (c) 2026 Tanaka Zinyengere and Snashco LLC.
# Licensed under the Apache License, Version 2.0 and the SneezeLab Ethical Use Addendum.
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from pathlib import Path

import numpy as np

from sneezelab.airflow.geometry import mouth_area_m2
from sneezelab.airflow.velocity import (
    implied_volume_L,
    sample_peak_time,
    sample_peak_velocity,
    velocity_curve,
)
from sneezelab.config import DISCLAIMER, LICENSE_FILES, MOTTO, PROJECT_ROOT
from sneezelab.droplets.ballistic import track_droplets
from sneezelab.droplets.distributions import sample_diameters, sample_droplet_velocities
from sneezelab.export.json_export import _clean
from sneezelab.export.unity_export import build_unity_payload
from sneezelab.models import Environment, Intervention, SneezeInput
from sneezelab.parameters.registry import ParameterRegistry, registry
from sneezelab.puff.bourouiba import puff_trajectory
from sneezelab.puff.evaporation import evaporate_diameter, nucleus_diameter_um
from sneezelab.puff.fallout import cunningham_correction
from sneezelab.scenarios.masks import apply_intervention, intervention_factors
from sneezelab.simulation.monte_carlo import monte_carlo
from sneezelab.simulation.sneeze import simulate
from sneezelab.validation.fixtures import fixture_input, fixture_result


@dataclass
class CheckResult:
    """One validation outcome."""

    id: str
    status: str  # "pass" | "fail" | "warn"
    expected: str
    actual: str
    message: str = ""

    def as_dict(self) -> dict[str, str]:
        return asdict(self)


def _ok(check_id: str, expected: str, actual: str, passed: bool) -> CheckResult:
    return CheckResult(
        id=check_id,
        status="pass" if passed else "fail",
        expected=expected,
        actual=actual,
    )


def _warn(check_id: str, expected: str, actual: str, message: str) -> CheckResult:
    return CheckResult(id=check_id, status="warn", expected=expected, actual=actual, message=message)


# --------------------------------------------------------------------------
# Airflow
# --------------------------------------------------------------------------
def check_air(retest: bool = False) -> list[CheckResult]:
    reg = registry()
    out: list[CheckResult] = []

    def near(check_id: str, name: str, target: float, tol: float) -> None:
        value = reg.value(name)
        out.append(_ok(check_id, f"{target} +/- {tol}", f"{value}", abs(value - target) <= tol))

    near("V-AIR-01", "peak_velocity", 15.9, 0.5)
    near("V-AIR-02", "duration", 430.0, 20.0)
    near("V-AIR-04", "spread_vertical", 15.1, 1.0)
    near("V-AIR-05", "spread_horizontal", 15.4, 1.0)

    # The default curve must peak at 20 ms; sampled peak times are a separate check.
    t_ms, v_ms = velocity_curve(15.9, 20.0, 430.0)
    idx = int(np.argmax(v_ms))
    out.append(
        _ok(
            "V-AIR-03",
            "peak at 20 +/- 5 ms",
            f"{t_ms[idx]:.1f} ms",
            abs(t_ms[idx] - 20.0) <= 5.0,
        )
    )

    sampled = [sample_peak_time(np.random.default_rng(2026 + i)) for i in range(200)]
    out.append(
        _ok(
            "V-AIR-08",
            "sampled peak time within 5-50 ms",
            f"{min(sampled):.1f}-{max(sampled):.1f} ms",
            all(5.0 <= value <= 50.0 for value in sampled),
        )
    )

    rng = np.random.default_rng(2026)
    peaks = np.array([sample_peak_velocity(rng) for _ in range(5000)])
    inside = float(np.mean((peaks >= 9.88) & (peaks <= 23.5)))
    out.append(
        _ok("V-AIR-06", ">= 95% of samples within 9.88-23.5", f"{inside:.1%}", inside >= 0.95)
    )

    area = mouth_area_m2(0.043)
    t_ms, v_ms = velocity_curve(15.9, 20.0, 430.0)
    volume = implied_volume_L(t_ms, v_ms, area)
    out.append(
        _ok(
            "V-AIR-07",
            "implied volume 0.3-2.0 L",
            f"{volume:.2f} L",
            0.3 <= volume <= 2.0,
        )
    )
    return out


# --------------------------------------------------------------------------
# Droplets
# --------------------------------------------------------------------------
def check_droplets() -> list[CheckResult]:
    reg = registry()
    rng = np.random.default_rng(7)
    out: list[CheckResult] = []

    han = sample_diameters(20000, "han_bimodal", rng)
    median_han = float(np.median(han))
    out.append(_ok("V-DROP-01", "han bimodal median 60-90 um", f"{median_han:.1f} um",
                   60.0 <= median_han <= 90.0))

    uni = sample_diameters(20000, "lognormal_unimodal", rng)
    median_uni = float(np.median(uni))
    out.append(_ok("V-DROP-02", "unimodal median 300-420 um", f"{median_uni:.1f} um",
                   300.0 <= median_uni <= 420.0))

    gamma = sample_diameters(20000, "gamma_unimodal", rng)
    gamma_mean = float(np.mean(gamma))
    gamma_target = float(np.mean(uni))
    gamma_err = abs(gamma_mean - gamma_target) / gamma_target
    out.append(
        _ok(
            "V-DROP-05",
            "gamma mean within 2% of unimodal mean",
            f"{gamma_mean:.1f} um vs {gamma_target:.1f} um ({gamma_err:.2%})",
            gamma_err < 0.02,
        )
    )

    velocities = sample_droplet_velocities(20000, 15.9, rng)
    fast = float(np.mean(velocities > 8.0))
    out.append(
        _ok("V-DROP-03", "fraction > 8 m/s < 15% (target < 10%)", f"{fast:.1%}", fast < 0.15)
    )

    cone = reg.value("droplet_cone")
    airflow_cone = reg.value("spread_vertical")
    out.append(
        _ok(
            "V-DROP-04",
            "droplet cone ~100 deg and wider than the 15 deg airflow cone",
            f"{cone} deg vs airflow {airflow_cone} deg",
            80.0 <= cone <= 120.0 and cone > 2.0 * airflow_cone,
        )
    )
    return out


# --------------------------------------------------------------------------
# Puff
# --------------------------------------------------------------------------
def check_puff() -> list[CheckResult]:
    t = np.linspace(0.0, 2.0, 401)
    centre, radius, extent = puff_trajectory(t, 15.9, 1.0)
    out: list[CheckResult] = [
        _ok("V-PUFF-01", "centre monotonic 0-2 s", f"{np.all(np.diff(centre) > 0)}",
            bool(np.all(np.diff(centre) > 0))),
        _ok("V-PUFF-02", "radius monotonic 0-2 s", f"{np.all(np.diff(radius) > 0)}",
            bool(np.all(np.diff(radius) > 0))),
    ]

    result = simulate(fixture_input(seed=11))
    lower_bound_flag = result.summary.get("max_extent_is_lower_bound") is True
    documented = "lower bound" in " ".join(result.warnings).lower()
    out.append(
        _ok("V-PUFF-03", "max extent documented as a lower bound", f"flag={lower_bound_flag}, "
            f"documented={documented}", lower_bound_flag and documented)
    )

    dry = simulate(fixture_input(seed=12, environment=Environment(
        relative_humidity_pct=20.0, humidity_label="dry")))
    humid = simulate(fixture_input(seed=12, environment=Environment(
        relative_humidity_pct=85.0, humidity_label="humid")))
    dry_1 = float(dry.summary["airborne_after_1s"])
    wet_1 = float(humid.summary["airborne_after_1s"])
    dry_10 = float(dry.summary["airborne_after_10s"])
    wet_10 = float(humid.summary["airborne_after_10s"])
    out.append(
        _ok(
            "V-PUFF-04",
            "dry airborne > humid airborne at 1 s and 10 s",
            f"1 s: {dry_1:.3f} vs {wet_1:.3f}; 10 s: {dry_10:.3f} vs {wet_10:.3f}",
            dry_1 > wet_1 and dry_10 > wet_10,
        )
    )

    t_evap = np.array([0.0, 0.01, 0.1, 1.0])
    sizes = np.asarray(evaporate_diameter(100.0, t_evap, 20.0, 20.0))
    nucleus = float(nucleus_diameter_um(100.0))
    decreasing = bool(np.all(np.diff(sizes) <= 1e-9))
    floored = bool(np.isclose(sizes[-1], nucleus, rtol=1e-6))
    out.append(
        _ok(
            "V-PUFF-05",
            f"diameter decreases, stops at nucleus {nucleus:.1f} um",
            f"{sizes.round(2).tolist()}",
            decreasing and floored,
        )
    )
    return out


# --------------------------------------------------------------------------
# Interventions
# --------------------------------------------------------------------------
def check_interventions() -> list[CheckResult]:
    base = simulate(fixture_input(seed=21))
    masked = apply_intervention(base, Intervention(mask="surgical"))
    ratio = float(masked.summary["range_p90_m"]) / float(base.summary["range_p90_m"])
    out = [
        _ok("V-MASK-01", "surgical mask range 0.35-0.55x baseline", f"{ratio:.3f}x",
            0.35 <= ratio <= 0.55)
    ]

    bent = intervention_factors(Intervention(head_bent=True))
    area_ratio = bent["range_multiplier"] ** 2
    out.append(
        _ok("V-HEAD-01", "head bend area 0.65-0.85x baseline", f"{area_ratio:.3f}x",
            0.65 <= area_ratio <= 0.85)
    )
    return out


# --------------------------------------------------------------------------
# Reproducibility and schema
# --------------------------------------------------------------------------
def check_reproducibility() -> list[CheckResult]:
    a = simulate(fixture_input(seed=42))
    b = simulate(fixture_input(seed=42))
    same_curve = a.velocity_curve.velocity_ms == b.velocity_curve.velocity_ms
    same_droplets = a.droplets.model_dump() == b.droplets.model_dump()
    out = [
        _ok(
            "V-REPRO-01",
            "same seed -> identical velocity curve and droplet sample",
            f"curve={same_curve}, droplets={same_droplets}",
            same_curve and same_droplets,
        )
    ]
    return out


def check_monte_carlo() -> list[CheckResult]:
    """Joint ensemble: reproducibility, mask ordering and influence ranking."""
    first = monte_carlo(fixture_input(seed=11), n=300)
    second = monte_carlo(fixture_input(seed=11), n=300)
    other = monte_carlo(fixture_input(seed=12), n=300)
    shift = abs(other.range_p50_m - first.range_p50_m) / max(first.range_p50_m, 1e-12)
    out = [
        _ok(
            "V-MC-01",
            "same seed -> identical Monte Carlo batch",
            f"p50 {first.range_p50_m:.4f} vs {second.range_p50_m:.4f} m",
            first.model_dump() == second.model_dump(),
        ),
        _ok(
            "V-MC-02",
            "a different seed moves p50 by < 5%",
            f"{first.range_p50_m:.3f} vs {other.range_p50_m:.3f} m ({shift:.1%})",
            shift <= 0.05,
        ),
    ]

    masked = monte_carlo(
        fixture_input(seed=11, intervention=Intervention(mask="surgical")), n=300
    )
    out.append(
        _ok(
            "V-MC-03",
            "masked p90 is below the unmasked p90 of the same ensemble",
            f"{masked.range_p90_m:.2f} vs {masked.baseline_range_p90_m:.2f} m "
            f"(ratio {masked.range_reduction_ratio_p90:.2f})",
            masked.range_p90_m < masked.baseline_range_p90_m,
        )
    )
    top = next(iter(first.sensitivity.get("range_p90_m", {})), "(none)")
    out.append(
        _ok(
            "V-MC-04",
            "peak velocity is the strongest rank influence on range",
            f"top driver {top}",
            top == "peak_velocity_ms",
        )
    )
    return out


def check_schema() -> list[CheckResult]:
    result = fixture_result(seed=31)
    payload = build_unity_payload(result)
    try:
        encoded = json.dumps(_clean(payload), allow_nan=False)
        clean = True
    except ValueError:
        encoded = ""
        clean = False
    required = {"credits", "timing", "emission", "particles", "puff", "gameplay", "audio",
                "disclaimer"}
    missing = sorted(required - set(payload))
    out = [
        _ok(
            "V-SCHEMA-01",
            "export serialises with no NaN/inf and has all required blocks",
            f"{len(encoded)} bytes, missing={missing}",
            clean and not missing,
        )
    ]
    return out


# --------------------------------------------------------------------------
# Licensing
# --------------------------------------------------------------------------
HEADER_AUTHOR = "Tanaka Zinyengere and Snashco LLC"
HEADER_LICENSE = "Apache"


def check_licensing() -> list[CheckResult]:
    out: list[CheckResult] = []

    missing = [name for name in LICENSE_FILES if not (PROJECT_ROOT / name).exists()]
    out.append(_ok("V-LIC-01", "all license files exist", f"missing={missing}", not missing))

    bad: list[str] = []
    for path in sorted(PROJECT_ROOT.rglob("*.py")):
        if any(part in {".git", "build", "dist", ".venv"} for part in path.parts):
            continue
        text = path.read_text(encoding="utf-8", errors="ignore")
        if HEADER_AUTHOR not in text or HEADER_LICENSE not in text:
            bad.append(str(path.relative_to(PROJECT_ROOT)))
    out.append(_ok("V-LIC-02", "every .py carries the copyright + Apache header",
                   f"missing header in {bad[:5]}" if bad else "all files OK", not bad))

    payload = build_unity_payload(fixture_result(seed=33))
    credits = payload.get("credits", {})
    credited = (
        credits.get("motto") == MOTTO
        and bool(credits.get("ethical_use"))
        and payload.get("disclaimer") == DISCLAIMER
    )
    out.append(
        _ok("V-LIC-03", "exports carry credits with motto and ethical use", f"{credited}",
            credited)
    )

    demo = PROJECT_ROOT / "sneezelab" / "demo" / "app.py"
    demo_text = demo.read_text(encoding="utf-8") if demo.exists() else ""
    footer_ok = MOTTO in demo_text and "Snashco LLC" in demo_text and "not a medical device" in demo_text
    out.append(
        _ok("V-LIC-04", "demo footer has motto, credits and disclaimer", f"{footer_ok}",
            footer_ok)
    )
    return out


# --------------------------------------------------------------------------
# Room effects and ballistic droplets
# --------------------------------------------------------------------------
def check_room_ballistic() -> list[CheckResult]:
    reg = registry()
    cc = float(cunningham_correction(0.5, reg))
    out = [
        _ok("V-CUNN-01", "Cunningham Cc(0.5 um) in [1.30, 1.39]", f"{cc:.3f}", 1.30 <= cc <= 1.39)
    ]

    windy = simulate(preset="outdoor_windy_sneeze", seed=42)
    drift = float(windy.summary["wind_drift_m_at_10s"])
    expect_drift = float(windy.input.environment.wind_speed_ms) * float(reg.value("simulation_end_time"))
    out.append(
        _ok(
            "V-ROOM-01",
            f"wind drift = speed x window ({expect_drift:.1f} m); downwind extent > still-air p90",
            f"drift {drift:.2f} m, downwind {windy.summary['downwind_extent_p90_m']:.2f} "
            f"vs range p90 {windy.summary['range_p90_m']:.2f} m",
            abs(drift - expect_drift) <= 0.5
            and float(windy.summary["downwind_extent_p90_m"]) > float(windy.summary["range_p90_m"]),
        )
    )

    still = simulate(fixture_input(seed=12, environment=Environment(ventilation_label="still")))
    aired = simulate(fixture_input(seed=12, environment=Environment(ventilation_label="well_ventilated")))
    out.append(
        _ok(
            "V-ROOM-02",
            "ventilation dilutes effective airborne fraction (still > well-ventilated)",
            f"still {still.summary['effective_airborne_after_10s']:.3f} "
            f"(decay {still.summary['ventilation_decay_at_10s']:.3f}) vs aired "
            f"{aired.summary['effective_airborne_after_10s']:.3f} "
            f"(decay {aired.summary['ventilation_decay_at_10s']:.3f})",
            float(still.summary["effective_airborne_after_10s"])
            > float(aired.summary["effective_airborne_after_10s"])
            and float(still.summary["ventilation_decay_at_10s"])
            > float(aired.summary["ventilation_decay_at_10s"]),
        )
    )

    rng = np.random.default_rng(5)
    diameters = np.array([2.0] * 200 + [500.0] * 200)
    tracked = track_droplets(diameters, np.full(400, 3.0), rng=rng, reg=reg)
    small_land = tracked["per_class"]["small"]["fraction_landed"]
    large_land = tracked["per_class"]["large"]["fraction_landed"]
    out.append(
        _ok(
            "V-BAL-01",
            "500 um droplets land within 10 s; 2 um droplets stay airborne",
            f"landed by 10 s: small {small_land:.2f}, large {large_land:.2f}",
            large_land > 0.8 and small_land < 0.05,
        )
    )
    return out


# --------------------------------------------------------------------------
# Runner
# --------------------------------------------------------------------------
def run_all(reg: ParameterRegistry | None = None) -> list[CheckResult]:
    """Run every check and return the outcomes in spec order."""
    reg = reg or registry()
    problems = reg.validate()
    results: list[CheckResult] = []
    if problems:
        results.append(
            CheckResult(
                id="V-PARAM-00",
                status="fail",
                expected="parameter registry has no structural problems",
                actual=f"{len(problems)} problem(s)",
                message="; ".join(problems[:5]),
            )
        )
    else:
        results.append(
            CheckResult(
                id="V-PARAM-00",
                status="pass",
                expected="parameter registry has no structural problems",
                actual=f"{len(reg.names())} parameters loaded",
            )
        )

    results.extend(check_air())
    results.extend(check_droplets())
    results.extend(check_puff())
    results.extend(check_room_ballistic())
    results.extend(check_interventions())
    results.extend(check_reproducibility())
    results.extend(check_monte_carlo())
    results.extend(check_schema())
    results.extend(check_licensing())
    return results


def summarize(results: list[CheckResult]) -> dict[str, int]:
    """Counts by status; ``fail`` drives the CLI exit code."""
    counts = {"pass": 0, "fail": 0, "warn": 0}
    for item in results:
        counts[item.status] = counts.get(item.status, 0) + 1
    return counts


def _unused(path: Path) -> None:  # pragma: no cover - keeps imports honest
    path.exists()


if __name__ == "__main__":  # pragma: no cover
    outcomes = run_all()
    for outcome in outcomes:
        print(f"{outcome.status.upper():5} {outcome.id:12} {outcome.actual}")
    print(summarize(outcomes))
