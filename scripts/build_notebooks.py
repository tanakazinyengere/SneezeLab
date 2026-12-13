"""Generate the six validation notebooks as valid .ipynb JSON.

Usage: python scripts/build_notebooks.py

The notebooks are thin wrappers over the library so the figures always come from the
shipping code, not from copies of it.

# SneezeLab - Copyright (c) 2026 Tanaka Zinyengere and Snashco LLC.
# Licensed under the Apache License, Version 2.0 and the SneezeLab Ethical Use Addendum.
"""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "notebooks"

SETUP = [
    "import numpy as np\n",
    "import matplotlib.pyplot as plt\n",
    "from sneezelab.parameters.registry import registry\n",
    "from sneezelab.config import MOTTO, DISCLAIMER\n",
    "print(MOTTO)\n",
]

NOTEBOOKS: dict[str, tuple[str, list[str]]] = {
    "01_validation_airflow": (
        "Validate the Han et al. 2021 velocity curve",
        [
            "from sneezelab.airflow.velocity import velocity_curve, curve_checks\n"
            "t, v = velocity_curve(15.9, 20.0, 430.0)\n"
            "print(curve_checks(t, v, 20.0))\n",
            "plt.figure(figsize=(8, 3))\n"
            "plt.plot(t, v)\n"
            "plt.axvline(20, color='r', ls='--', label='peak 20 ms')\n"
            "plt.xlabel('time (ms)'); plt.ylabel('velocity (m/s)'); plt.legend()\n"
            "plt.title('Sneeze velocity-time curve (Han 2021 ensemble)'); plt.show()\n",
            "from sneezelab.airflow.velocity import sample_peak_velocity, sample_duration\n"
            "rng = np.random.default_rng(2026)\n"
            "peaks = [sample_peak_velocity(rng) for _ in range(5000)]\n"
            "durations = [sample_duration(rng) for _ in range(5000)]\n"
            "print('peak p5/p50/p95', np.percentile(peaks, [5, 50, 95]))\n"
            "print('duration p5/p50/p95', np.percentile(durations, [5, 50, 95]))\n",
        ],
    ),
    "02_validation_droplets": (
        "Droplet size distributions vs Han et al. 2013",
        [
            "from sneezelab.droplets.distributions import sample_diameters\n"
            "rng = np.random.default_rng(3)\n"
            "han = sample_diameters(50000, 'han_bimodal', rng)\n"
            "uni = sample_diameters(50000, 'lognormal_unimodal', rng)\n"
            "print('han median', np.median(han), 'unimodal median', np.median(uni))\n",
            "bins = np.geomspace(1, 1000, 60)\n"
            "plt.figure(figsize=(8, 3))\n"
            "plt.hist(han, bins=bins, alpha=0.6, label='han bimodal')\n"
            "plt.hist(uni, bins=bins, alpha=0.6, label='unimodal')\n"
            "plt.xscale('log'); plt.xlabel('diameter (um)'); plt.ylabel('count'); plt.legend()\n"
            "plt.title('Droplet size distributions'); plt.show()\n",
        ],
    ),
    "03_validation_puff": (
        "Puff trajectory against Bourouiba scaling",
        [
            "from sneezelab.puff.bourouiba import puff_trajectory\n"
            "t = np.linspace(0, 10, 201)\n"
            "centre, radius, extent = puff_trajectory(t, 15.9, 1.0)\n"
            "print('monotonic centre', bool(np.all(np.diff(centre) > 0)))\n",
            "plt.figure(figsize=(8, 3))\n"
            "plt.plot(t, centre, label='centre')\n"
            "plt.plot(t, extent, label='max extent (LOWER BOUND)')\n"
            "plt.fill_between(t, centre - radius, centre + radius, alpha=0.2, label='radius')\n"
            "plt.xlabel('time (s)'); plt.ylabel('distance (m)'); plt.legend()\n"
            "plt.title('Turbulent puff trajectory'); plt.show()\n",
        ],
    ),
    "04_humidity_effect": (
        "Dry vs humid airborne fraction (Liu et al. 2021)",
        [
            "from sneezelab.models import Environment\n"
            "from sneezelab.simulation.sneeze import simulate\n"
            "from sneezelab.validation.fixtures import fixture_input\n"
            "dry = simulate(fixture_input(seed=12, environment=Environment(relative_humidity_pct=20)))\n"
            "humid = simulate(fixture_input(seed=12, environment=Environment(relative_humidity_pct=85)))\n"
            "print('1s dry/humid', dry.summary['airborne_after_1s'], humid.summary['airborne_after_1s'])\n"
            "print('10s dry/humid', dry.summary['airborne_after_10s'], humid.summary['airborne_after_10s'])\n",
            "plt.figure(figsize=(8, 3))\n"
            "plt.plot(dry.puff.t_s, dry.puff.airborne_fraction, label='dry 20% RH')\n"
            "plt.plot(humid.puff.t_s, humid.puff.airborne_fraction, label='humid 85% RH')\n"
            "plt.xlabel('time (s)'); plt.ylabel('airborne fraction'); plt.legend()\n"
            "plt.title('Humidity keeps nuclei airborne'); plt.show()\n",
        ],
    ),
    "05_mask_and_head_angle": (
        "Interventions: masks and head angle",
        [
            "from sneezelab.models import Intervention\n"
            "from sneezelab.scenarios.masks import apply_intervention\n"
            "from sneezelab.simulation.sneeze import simulate\n"
            "from sneezelab.validation.fixtures import fixture_input\n"
            "base = simulate(fixture_input(seed=21))\n"
            "for mask in ('none', 'cloth', 'surgical', 'n95', 'hand', 'elbow'):\n"
            "    r = apply_intervention(base, Intervention(mask=mask))\n"
            "    print(mask, round(r.summary['range_p90_m'], 2), 'm')\n",
            "bent = apply_intervention(base, Intervention(head_bent=True))\n"
            "print('head bent area ratio', bent.summary['contamination_area_ratio'])\n",
        ],
    ),
    "06_game_presets": (
        "The eight v1 game presets",
        [
            "from sneezelab.scenarios.presets import list_presets\n"
            "from sneezelab.simulation.sneeze import simulate\n"
            "for name in list_presets():\n"
            "    r = simulate(preset=name, seed=1)\n"
            "    print(f\"{name:30} p50 {r.summary['range_p50_m']:.2f} m  p90 {r.summary['range_p90_m']:.2f} m\")\n",
            "from sneezelab.export.unity_export import build_unity_payload\n"
            "payload = build_unity_payload(simulate(preset='violent_allergy_indoor_dry', seed=1))\n"
            "print(sorted(payload))\n"
            "print(payload['gameplay'])\n",
        ],
    ),
}


def code_cell(source: str) -> dict[str, object]:
    return {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": source.splitlines(keepends=True),
    }


def markdown_cell(text: str) -> dict[str, object]:
    return {"cell_type": "markdown", "metadata": {}, "source": [text]}


def build(name: str, title: str, cells: list[str]) -> dict[str, object]:
    notebook = {
        "cells": [
            markdown_cell(
                f"# {title}\n\nPart of SneezeLab. Scenario estimates, not predictions for a "
                "specific person. See `docs/VALIDATION.md`."
            ),
            code_cell("".join(SETUP)),
            *[code_cell(cell) for cell in cells],
            code_cell("print(DISCLAIMER)\n"),
        ],
        "metadata": {
            "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
            "language_info": {"name": "python", "version": "3.10"},
        },
        "nbformat": 4,
        "nbformat_minor": 5,
    }
    return notebook


def main() -> int:
    OUT.mkdir(exist_ok=True)
    count = 0
    for name, (title, cells) in NOTEBOOKS.items():
        path = OUT / f"{name}.ipynb"
        path.write_text(json.dumps(build(name, title, cells), indent=1), encoding="utf-8")
        json.loads(path.read_text(encoding="utf-8"))
        count += 1
    print(f"Wrote {count} notebooks to {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
