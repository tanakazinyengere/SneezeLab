"""SneezeLab interactive demo: sliders in, distributions and a puff animation out.

Run with::

    streamlit run sneezelab/demo/app.py
    python -m sneezelab.demo

# SneezeLab - Copyright (c) 2026 Tanaka Zinyengere and Snashco LLC.
# Licensed under the Apache License, Version 2.0 and the SneezeLab Ethical Use Addendum.
"""

from __future__ import annotations

import json

import numpy as np
import streamlit as st

from sneezelab.config import (
    AUTHORS,
    COPYRIGHT,
    DISCLAIMER,
    ETHICAL_USE,
    MOTTO,
    REPO_URL,
    VERSION,
    credits,
)
from sneezelab.export.unity_export import build_unity_payload
from sneezelab.models import Environment, Intervention, SneezeInput
from sneezelab.scenarios.presets import preset_names
from sneezelab.simulation.monte_carlo import monte_carlo
from sneezelab.simulation.sneeze import simulate

FOOTER = f"{MOTTO} - {COPYRIGHT}. Built by {', '.join(AUTHORS)}."
ETHICS = ETHICAL_USE


def sidebar() -> dict[str, object]:
    """Collect every control from SPEC section 17."""
    st.sidebar.header("SneezeLab controls")
    preset = st.sidebar.selectbox("Preset", ["custom"] + preset_names())
    peak = st.sidebar.slider("Peak velocity (m/s)", 5.0, 30.0, 15.9, 0.1)
    duration = st.sidebar.slider("Duration (ms)", 100.0, 800.0, 430.0, 5.0)
    humidity = st.sidebar.slider("Relative humidity (%)", 10.0, 90.0, 45.0, 1.0)
    temperature = st.sidebar.slider("Temperature (C)", 15.0, 30.0, 20.0, 0.5)
    mask = st.sidebar.selectbox("Mask", ["none", "cloth", "surgical", "n95", "hand", "elbow"])
    head_angle = st.sidebar.slider("Head angle down (deg)", 0.0, 90.0, 0.0, 1.0)
    distribution = st.sidebar.selectbox(
        "Droplet distribution",
        [
            "han_bimodal",
            "lognormal_bimodal",
            "lognormal_unimodal",
            "gamma_unimodal",
            "pareto",
        ],
    )
    n_samples = st.sidebar.slider("Monte Carlo samples", 100, 5000, 500, 100)
    seed = st.sidebar.number_input("Seed", value=42, step=1)
    return {
        "preset": None if preset == "custom" else preset,
        "peak": peak,
        "duration": duration,
        "humidity": humidity,
        "temperature": temperature,
        "mask": mask,
        "head_angle": head_angle,
        "distribution": distribution,
        "n_samples": n_samples,
        "seed": int(seed),
    }


def build_input(controls: dict[str, object]) -> SneezeInput:
    return SneezeInput(
        peak_velocity_ms=float(controls["peak"]),  # type: ignore[arg-type]
        duration_ms=float(controls["duration"]),  # type: ignore[arg-type]
        droplet_distribution=str(controls["distribution"]),  # type: ignore[arg-type]
        environment=Environment(
            relative_humidity_pct=float(controls["humidity"]),  # type: ignore[arg-type]
            temperature_C=float(controls["temperature"]),  # type: ignore[arg-type]
        ),
        intervention=Intervention(
            mask=str(controls["mask"]),  # type: ignore[arg-type]
            head_angle_deg=float(controls["head_angle"]),  # type: ignore[arg-type]
        ),
        seed=int(controls["seed"]),  # type: ignore[arg-type]
        n_samples=int(controls["n_samples"]),  # type: ignore[arg-type]
    )


def main() -> None:
    st.set_page_config(page_title="SneezeLab", page_icon="🤧", layout="wide")
    st.title("SneezeLab - Saving the World with each Sneeze.")
    st.caption(f"v{VERSION} - scenario estimates, not predictions for a specific person")

    controls = sidebar()
    if controls["preset"]:
        result = simulate(preset=str(controls["preset"]), seed=int(controls["seed"]))  # type: ignore[arg-type]
    else:
        result = simulate(build_input(controls))

    left, right = st.columns(2)
    with left:
        st.subheader("Velocity-time curve")
        st.line_chart(
            {"velocity_ms": result.velocity_curve.velocity_ms},
            x_label="time (ms, 1 ms steps)",
            y_label="m/s",
        )
        st.subheader("Puff centre and radius")
        st.line_chart(
            {
                "centre_m": result.puff.centre_m,
                "radius_m": result.puff.radius_m,
                "max_extent_m": result.puff.max_extent_m,
            },
            x_label="time (0-10 s, 201 steps)",
        )
    with right:
        st.subheader("Range distribution")
        st.metric("p50 range (m)", f"{result.summary['range_p50_m']:.2f}")
        st.metric("p90 range (m)", f"{result.summary['range_p90_m']:.2f}")
        st.metric("p95 range (m)", f"{result.summary['range_p95_m']:.2f}")
        st.subheader("Airborne fraction over time")
        st.line_chart(
            {"airborne": result.puff.airborne_fraction, "deposited": result.puff.deposited_fraction},
            x_label="time (0-10 s)",
        )

    st.subheader("Droplets")
    cols = st.columns(4)
    cols[0].metric("median diameter (um)", f"{result.droplets.diameter_median_um:.0f}")
    cols[1].metric("small < 5 um", f"{result.droplets.fraction_small_lt_5um:.0%}")
    cols[2].metric("mid 5-100 um", f"{result.droplets.fraction_mid_5_to_100um:.0%}")
    cols[3].metric("large > 100 um", f"{result.droplets.fraction_large_gt_100um:.0%}")

    st.subheader("Sneeze ensemble")
    n = int(controls["n_samples"])  # type: ignore[arg-type]
    if controls["preset"]:
        batch = monte_carlo(preset=str(controls["preset"]), n=n, seed=int(controls["seed"]))  # type: ignore[arg-type]
    else:
        batch = monte_carlo(build_input(controls), n=n)
    cols = st.columns(4)
    cols[0].metric("range p50 (m)", f"{batch.range_p50_m:.2f}")
    cols[1].metric("range p90 (m)", f"{batch.range_p90_m:.2f}")
    cols[2].metric(
        "airborne after 10 s", f"{batch.airborne_after_10s_p50:.0%}",
        help=f"p10-p90 {batch.airborne_after_10s_p10:.0%}-{batch.airborne_after_10s_p90:.0%}",
    )
    cols[3].metric(
        "puff volume p50 (L)", f"{batch.implied_volume_p50_L:.2f}",
        help=f"p10-p90 {batch.implied_volume_p10_L:.2f}-{batch.implied_volume_p90_L:.2f} L",
    )
    if batch.range_reduction_ratio_p90 < 1.0:
        st.caption(
            f"Masked p90 {batch.range_p90_m:.2f} m vs unmasked "
            f"{batch.baseline_range_p90_m:.2f} m (ratio {batch.range_reduction_ratio_p90:.2f}); "
            f"mask fit band {batch.mask_multiplier_p10:.2f}-{batch.mask_multiplier_p90:.2f}."
        )
    for output, drivers in batch.sensitivity.items():
        st.caption(
            f"Rank influence on {output}: "
            + ", ".join(f"{name} {rho:+.2f}" for name, rho in drivers.items())
        )

    if result.warnings:
        st.subheader("Warnings")
        for warning in result.warnings:
            st.warning(warning)

    payload = build_unity_payload(result)
    st.download_button(
        "Export Unity JSON",
        data=json.dumps(payload, indent=2, allow_nan=False),
        file_name="sneezelab_unity.json",
        mime="application/json",
    )

    st.divider()
    st.caption(MOTTO)
    st.caption(FOOTER)
    st.caption("By Tanaka Zinyengere and Snashco LLC - Apache-2.0 + Ethical Use Addendum")
    st.caption(ETHICS)
    st.caption("SneezeLab is not a medical device. It does not diagnose, treat, or predict disease.")
    st.caption(DISCLAIMER)
    st.caption(REPO_URL)
    st.caption(f"credits: {credits()['copyright']}")


if __name__ == "__main__":
    main()
