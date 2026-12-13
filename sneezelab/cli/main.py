"""``sneezelab`` CLI: run, monte-carlo, validate, export, preset, param.

# SneezeLab - Copyright (c) 2026 Tanaka Zinyengere and Snashco LLC.
# Licensed under the Apache License, Version 2.0 and the SneezeLab Ethical Use Addendum.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from sneezelab.config import (
    AUTHORS,
    COPYRIGHT,
    DISCLAIMER,
    ETHICAL_USE,
    MOTTO,
    REPO_URL,
    VERSION,
)
from sneezelab.export import ENGINES, export
from sneezelab.models import SneezeInput
from sneezelab.parameters.registry import registry
from sneezelab.scenarios.presets import PRESET_WARNINGS, get_preset, list_presets, preset_names
from sneezelab.simulation.monte_carlo import monte_carlo
from sneezelab.simulation.sneeze import simulate
from sneezelab.validation.checks import run_all, summarize

EPILOG = f"""\
{MOTTO}
By {", ".join(AUTHORS)} - {COPYRIGHT.replace("Copyright (c) ", "")}
Code Apache-2.0 + Ethical Use Addendum. Data CC-BY-4.0.
{ETHICAL_USE}

{DISCLAIMER}

{REPO_URL}
"""


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="sneezelab",
        description="SneezeLab: open, validated mechanics of a sneeze - trigger to puff.",
        epilog=EPILOG,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--version", action="version", version=f"sneezelab {VERSION}")
    parser.add_argument("--json", action="store_true", help="machine-readable JSON output")
    sub = parser.add_subparsers(dest="command", required=True)

    run = sub.add_parser("run", help="simulate one sneeze", epilog=EPILOG,
                         formatter_class=argparse.RawDescriptionHelpFormatter)
    run.add_argument("--preset", choices=preset_names())
    run.add_argument("--input", type=Path, help="SneezeInput JSON file")
    run.add_argument("--seed", type=int)
    run.add_argument("--output", type=Path)
    run.add_argument("--json", action="store_true", help=argparse.SUPPRESS)

    mc = sub.add_parser("monte-carlo", help="simulate a batch and report percentiles",
                        epilog=EPILOG,
                        formatter_class=argparse.RawDescriptionHelpFormatter)
    mc.add_argument("--preset", choices=preset_names())
    mc.add_argument("--input", type=Path)
    mc.add_argument("--n", type=int, default=1000)
    mc.add_argument("--seed", type=int)
    mc.add_argument("--output", type=Path)
    mc.add_argument("--json", action="store_true", help=argparse.SUPPRESS)

    validate = sub.add_parser("validate", help="run the published validation checks",
                             epilog=EPILOG,
                             formatter_class=argparse.RawDescriptionHelpFormatter)
    validate.add_argument("--verbose", action="store_true")
    validate.add_argument("--json", action="store_true", help=argparse.SUPPRESS)

    exp = sub.add_parser("export", help="export a preset for a game engine", epilog=EPILOG,
                         formatter_class=argparse.RawDescriptionHelpFormatter)
    exp.add_argument("--preset", required=True, choices=preset_names())
    exp.add_argument("--format", default="unity", choices=sorted(ENGINES))
    exp.add_argument("--seed", type=int)
    exp.add_argument("--output", type=Path, required=True)
    exp.add_argument("--json", action="store_true", help=argparse.SUPPRESS)

    preset = sub.add_parser("preset", help="list or show presets", epilog=EPILOG,
                            formatter_class=argparse.RawDescriptionHelpFormatter)
    preset.add_argument("action", choices=["list", "show"])
    preset.add_argument("name", nargs="?")
    preset.add_argument("--json", action="store_true", help=argparse.SUPPRESS)

    param = sub.add_parser("param", help="list or show parameters", epilog=EPILOG,
                           formatter_class=argparse.RawDescriptionHelpFormatter)
    param.add_argument("action", choices=["list", "show"])
    param.add_argument("name", nargs="?")
    param.add_argument("--json", action="store_true", help=argparse.SUPPRESS)
    return parser


def _load_input(path: Path | None) -> SneezeInput | None:
    if path is None:
        return None
    return SneezeInput.model_validate_json(path.read_text(encoding="utf-8"))


def _write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, allow_nan=False), encoding="utf-8")


def cmd_run(args: argparse.Namespace) -> int:
    result = simulate(
        input=_load_input(args.input), preset=args.preset, seed=args.seed
    )
    payload = result.model_dump(mode="json")
    if args.output:
        _write_json(args.output, payload)
    if args.json:
        print(json.dumps({"summary": result.summary, "warnings": result.warnings,
                          "seed_used": result.seed_used}, indent=2))
    else:
        print(f"SneezeLab {VERSION} - {MOTTO}")
        print("-" * 64)
        for key in (
            "preset", "peak_velocity_ms", "duration_ms", "range_p50_m", "range_p90_m",
            "range_p95_m", "airborne_after_1s", "airborne_after_10s",
            "effective_airborne_after_10s", "ballistic_landing_p90_m",
            "downwind_extent_p90_m", "wall_hit", "humidity_label",
            "mask_multiplier", "sound_radius_m",
        ):
            if key in result.summary:
                value = result.summary[key]
                print(f"{key:24} {value if isinstance(value, str) else round(value, 4) if isinstance(value, float) else value}")
        print(f"seed_used                {result.seed_used}")
        if result.warnings:
            print("\nWarnings:")
            for warning in result.warnings:
                print(f"  - {warning}")
        print(f"\n{ETHICAL_USE}\n{DISCLAIMER}")
    return 0


def cmd_monte_carlo(args: argparse.Namespace) -> int:
    batch = monte_carlo(
        input=_load_input(args.input), n=args.n, preset=args.preset, seed=args.seed
    )
    payload = batch.model_dump(mode="json")
    if args.output:
        _write_json(args.output, payload)
    if args.json:
        print(json.dumps(payload, indent=2))
    else:
        print(f"Monte Carlo - {batch.n_samples} sneezes (seed {batch.seed_used}, "
              f"{batch.ensemble} ensemble)")
        print(f"range p10/p50/p90/p95 m: {batch.range_p10_m:.2f} / {batch.range_p50_m:.2f} / "
              f"{batch.range_p90_m:.2f} / {batch.range_p95_m:.2f}")
        print(f"puff volume p10/p50/p90 L: {batch.implied_volume_p10_L:.2f} / "
              f"{batch.implied_volume_p50_L:.2f} / {batch.implied_volume_p90_L:.2f}")
        print(f"airborne after 1 s: {batch.airborne_after_1s_p50:.3f} (p10-p90 "
              f"{batch.airborne_after_1s_p10:.3f}-{batch.airborne_after_1s_p90:.3f})  "
              f"after 10 s: {batch.airborne_after_10s_p50:.3f} (p10-p90 "
              f"{batch.airborne_after_10s_p10:.3f}-{batch.airborne_after_10s_p90:.3f})")
        print(f"effective airborne after 10 s (ventilation-diluted): "
              f"{batch.effective_airborne_after_10s_p50:.3f} "
              f"(decay {batch.ventilation_decay_at_10s:.3f}); wind drift "
              f"{batch.wind_drift_m_at_10s:.1f} m, downwind p90 {batch.downwind_extent_p90_m:.2f} m")
        if batch.range_reduction_ratio_p90 < 1.0:
            print(f"masked p90 {batch.range_p90_m:.2f} m vs unmasked {batch.baseline_range_p90_m:.2f} m "
                  f"(ratio {batch.range_reduction_ratio_p90:.2f}, fit band "
                  f"{batch.mask_multiplier_p10:.2f}-{batch.mask_multiplier_p90:.2f})")
        for output, drivers in batch.sensitivity.items():
            top = ", ".join(f"{name} {rho:+.2f}" for name, rho in drivers.items())
            print(f"rank influence on {output}: {top}")
    return 0


def cmd_validate(args: argparse.Namespace) -> int:
    results = run_all()
    counts = summarize(results)
    if args.json:
        print(json.dumps({"counts": counts, "checks": [r.as_dict() for r in results]}, indent=2))
    else:
        for item in results:
            if item.status == "pass" and not args.verbose:
                continue
            print(f"[{item.status.upper():4}] {item.id:12} expected: {item.expected}")
            print(f"            actual: {item.actual}")
            if item.message:
                print(f"            note: {item.message}")
        print(f"\n{counts['pass']} pass, {counts['fail']} fail, {counts['warn']} warn")
    return 1 if counts["fail"] else 0


def cmd_export(args: argparse.Namespace) -> int:
    result = simulate(preset=args.preset, seed=args.seed)
    payload = export(result, args.format, str(args.output))
    if args.json:
        print(json.dumps({"output": str(args.output), "format": args.format,
                          "bytes": len(json.dumps(payload))}, indent=2))
    else:
        print(f"Wrote {args.format} export to {args.output}")
        print(f"{MOTTO} - credits embedded, they cannot be stripped.")
    return 0


def cmd_preset(args: argparse.Namespace) -> int:
    if args.action == "list":
        table = list_presets()
        if args.json:
            print(json.dumps({name: body.get("use_case") for name, body in table.items()}, indent=2))
        else:
            for name, body in table.items():
                print(f"{name:32} {body.get('use_case', '')}")
        return 0
    if not args.name:
        print("preset show needs a preset name", file=sys.stderr)
        return 2
    sneeze_input = get_preset(args.name)
    payload = sneeze_input.model_dump(mode="json")
    payload["warnings"] = PRESET_WARNINGS.get(args.name, [])
    if args.json:
        print(json.dumps(payload, indent=2))
    else:
        print(f"{args.name}: peak {sneeze_input.peak_velocity_ms} m/s, "
              f"duration {sneeze_input.duration_ms} ms, "
              f"{sneeze_input.droplet_distribution}, mask {sneeze_input.intervention.mask}")
        for warning in PRESET_WARNINGS.get(args.name, []):
            print(f"  warning: {warning}")
    return 0


def cmd_param(args: argparse.Namespace) -> int:
    reg = registry()
    if args.action == "list":
        names = reg.names()
        if args.json:
            print(json.dumps(names, indent=2))
        else:
            for name in names:
                entry = reg.get(name)
                print(f"{name:32} {entry.value:>12} {entry.unit:12} {entry.source}")
        return 0
    if not args.name:
        print("param show needs a parameter name", file=sys.stderr)
        return 2
    entry = reg.get(args.name)
    if args.json:
        print(json.dumps(entry.model_dump(mode="json"), indent=2))
    else:
        print(f"{args.name} = {entry.value} {entry.unit}")
        print(f"source: {entry.source} ({entry.source_url})")
        if entry.method:
            print(f"method: {entry.method}")
        if entry.warning:
            print(f"warning: {entry.warning}")
    return 0


HANDLERS = {
    "run": cmd_run,
    "monte-carlo": cmd_monte_carlo,
    "validate": cmd_validate,
    "export": cmd_export,
    "preset": cmd_preset,
    "param": cmd_param,
}


def main(argv: list[str] | None = None) -> int:
    """Entry point used by the console script and ``python -m sneezelab``."""
    parser = _build_parser()
    args = parser.parse_args(argv)
    if getattr(args, "json", False):
        args.json = True
    return HANDLERS[args.command](args)


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
