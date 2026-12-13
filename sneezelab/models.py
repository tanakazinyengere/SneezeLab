"""Core Pydantic v2 data models (SPEC section 4).

Every model supports ``.model_dump()`` and ``.model_json_schema()``.

# SneezeLab - Copyright (c) 2026 Tanaka Zinyengere and Snashco LLC.
# Licensed under the Apache License, Version 2.0 and the SneezeLab Ethical Use Addendum.
"""

from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field

Distribution = Literal[
    "lognormal_unimodal",
    "lognormal_bimodal",
    "gamma_unimodal",
    "pareto",
    "han_bimodal",
]
MaskType = Literal["none", "cloth", "surgical", "n95", "hand", "elbow"]
Ventilation = Literal["still", "poor", "normal", "well_ventilated", "outdoor"]
HumidityLabel = Literal["dry", "normal", "humid"]
TriggerType = Literal[
    "dust",
    "pollen",
    "smoke",
    "capsaicin",
    "cold_air",
    "bright_light",
    "allergen",
    "infection",
    "unknown",
    "custom",
]


class PersonProfile(BaseModel):
    """Who is sneezing. Reflex layer only - never used for diagnosis."""

    model_config = ConfigDict(extra="forbid")

    age_years: float | None = Field(default=None, ge=0, le=120)
    height_m: float | None = Field(default=None, ge=0.3, le=2.5)
    mouth_width_m: float = Field(default=0.043, gt=0, le=0.15)
    exhaled_volume_L: float = Field(default=1.0, ge=0.05, le=4.0)
    sensitivity: float = Field(default=0.5, ge=0.0, le=1.0)
    has_allergy: bool | None = None
    has_respiratory_condition: bool | None = None
    notes: str = ""


class Trigger(BaseModel):
    """A single provocation event. Probabilistic, never deterministic."""

    model_config = ConfigDict(extra="forbid")

    type: TriggerType = "unknown"
    intensity: float = Field(default=0.5, ge=0.0, le=1.0)
    duration_s: float = Field(default=1.0, ge=0.0, le=600.0)
    label: str = ""


class Environment(BaseModel):
    """Room or outdoor environment."""

    model_config = ConfigDict(extra="forbid")

    temperature_C: float = Field(default=20.0, ge=-20.0, le=50.0)
    relative_humidity_pct: float = Field(default=45.0, ge=0.0, le=100.0)
    humidity_label: HumidityLabel | None = None
    wind_speed_ms: float = Field(default=0.0, ge=0.0, le=15.0)
    wind_direction_deg: float = Field(default=0.0, ge=0.0, le=360.0)
    room_volume_m3: float | None = Field(default=None, gt=0)
    air_changes_per_hour: float | None = Field(default=None, ge=0)
    ventilation_label: Ventilation = "normal"


class Intervention(BaseModel):
    """Mask, hand, elbow, head angle, tissue. First-class inputs."""

    model_config = ConfigDict(extra="forbid")

    mask: MaskType = "none"
    head_angle_deg: float = Field(default=0.0, ge=-30.0, le=90.0)
    head_bent: bool = False
    tissue: bool = False


class SneezeInput(BaseModel):
    """Everything needed for one sneeze. Defaults are the Han 2021 ensemble."""

    model_config = ConfigDict(extra="forbid")

    person: PersonProfile = Field(default_factory=PersonProfile)
    trigger: Trigger | None = None
    environment: Environment = Field(default_factory=Environment)
    intervention: Intervention = Field(default_factory=Intervention)
    peak_velocity_ms: float | None = Field(default=None, gt=0, le=60)
    duration_ms: float | None = Field(default=None, gt=0, le=2000)
    droplet_distribution: Distribution = "han_bimodal"
    seed: int | None = None
    n_droplets: int = Field(default=10000, ge=10, le=100_000)
    n_samples: int = Field(default=1000, ge=10, le=20_000)


class VelocityCurve(BaseModel):
    """Airflow velocity-time curve in metres per second."""

    t_ms: list[float]
    velocity_ms: list[float]
    peak_velocity_ms: float
    peak_time_ms: float
    duration_ms: float
    implied_volume_L: float = 0.0
    spread_vertical_deg: float = 15.1
    spread_horizontal_deg: float = 15.4


class DropletStats(BaseModel):
    """Summary of the sampled droplet population."""

    n_droplets: int
    diameter_median_um: float
    diameter_p10_um: float
    diameter_p90_um: float
    diameter_mean_um: float
    fraction_small_lt_5um: float
    fraction_mid_5_to_100um: float
    fraction_large_gt_100um: float
    velocity_mean_ms: float
    velocity_p90_ms: float
    velocity_max_ms: float
    droplet_cone_deg: float = 100.0
    # Ballistic (Lagrangian) tracking, filled by ``simulate``; None when absent.
    ballistic_n_tracked: int = 0
    ballistic_landing_p50_m: float | None = None
    ballistic_landing_p90_m: float | None = None
    ballistic_fraction_airborne_10s: float | None = None
    landing_median_small_m: float | None = None
    landing_median_mid_m: float | None = None
    landing_median_large_m: float | None = None
    fraction_landed_small: float | None = None
    fraction_landed_mid: float | None = None
    fraction_landed_large: float | None = None


class PuffTrajectory(BaseModel):
    """Turbulent puff centre, radius and extent over time.

    ``max_extent_m`` is a LOWER BOUND for the farthest reach, never a hard maximum.
    """

    t_s: list[float]
    centre_m: list[float]
    radius_m: list[float]
    max_extent_m: list[float]
    airborne_fraction: list[float]
    deposited_fraction: list[float]
    # Room effects (filled by ``simulate``); empty on hand-built trajectories.
    world_centre_m: list[list[float]] = Field(default_factory=list)
    ventilation_decay: list[float] = Field(default_factory=list)
    wind_offset_m: list[list[float]] = Field(default_factory=list)


class SneezeResult(BaseModel):
    """Complete reproducible output of one sneeze."""

    input: SneezeInput
    velocity_curve: VelocityCurve
    droplets: DropletStats
    puff: PuffTrajectory
    summary: dict[str, Any]
    warnings: list[str] = Field(default_factory=list)
    parameter_versions: dict[str, str] = Field(default_factory=dict)
    seed_used: int
    model_version: str = "0.3.0"
    credits: dict[str, Any] = Field(default_factory=dict)
    disclaimer: str = ""


class MonteCarloResult(BaseModel):
    """Batch of sneezes reduced to percentiles.

    ``ensemble`` is ``"joint"`` when every sneeze resampled its whole airflow curve
    (peak, duration, peak time and the exhaled volume implied by that curve) plus mask
    fit, or ``"fixed"`` when only peak velocity varied around a pinned scenario.
    ``sensitivity`` maps an output to Spearman rank correlations against each sampled
    driver; drivers are not independent, so treat the ranking as indicative.
    """

    n_samples: int
    seed_used: int
    range_p10_m: float
    range_p50_m: float
    range_p90_m: float
    range_p95_m: float
    airborne_after_1s_p50: float
    airborne_after_10s_p50: float
    peak_velocity_p50_ms: float
    peak_velocity_p90_ms: float
    duration_p50_ms: float
    model_version: str = "0.3.0"
    credits: dict[str, Any] = Field(default_factory=dict)
    disclaimer: str = ""
    ensemble: Literal["joint", "fixed"] = "joint"
    airborne_after_1s_p10: float = 0.0
    airborne_after_1s_p90: float = 0.0
    airborne_after_10s_p10: float = 0.0
    airborne_after_10s_p90: float = 0.0
    implied_volume_p10_L: float = 0.0
    implied_volume_p50_L: float = 0.0
    implied_volume_p90_L: float = 0.0
    mask_multiplier_p10: float = 1.0
    mask_multiplier_p90: float = 1.0
    baseline_range_p50_m: float = 0.0
    baseline_range_p90_m: float = 0.0
    range_reduction_ratio_p90: float = 1.0
    sensitivity: dict[str, dict[str, float]] = Field(default_factory=dict)
    warnings: list[str] = Field(default_factory=list)
    # Room (ventilation + wind) scenario fields, filled by ``monte_carlo``.
    effective_airborne_after_1s_p50: float = 0.0
    effective_airborne_after_10s_p50: float = 0.0
    ventilation_decay_at_10s: float = 1.0
    wind_drift_m_at_10s: float = 0.0
    downwind_extent_p90_m: float = 0.0


class Cone(BaseModel):
    """Emission cone: origin, forward direction and half-angles."""

    origin_m: list[float] = Field(default_factory=lambda: [0.0, 0.0, 0.0])
    direction: list[float] = Field(default_factory=lambda: [0.0, 0.0, 1.0])
    vertical_deg: float = 15.1
    horizontal_deg: float = 15.4
