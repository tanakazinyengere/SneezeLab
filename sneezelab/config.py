"""SneezeLab constants: identity, credits, disclaimer, paths.

# SneezeLab - Copyright (c) 2026 Tanaka Zinyengere and Snashco LLC.
# Licensed under the Apache License, Version 2.0 and the SneezeLab Ethical Use Addendum.
"""

from __future__ import annotations

from pathlib import Path

VERSION = "0.2.0"
MODEL_VERSION = "0.2.0"
REPO_URL = "https://github.com/tanakazinyengere/SneezeLab"
MOTTO = "Saving the World with each Sneeze."
AUTHORS = ["Tanaka Zinyengere"]
COPYRIGHT_HOLDER = "Tanaka Zinyengere and Snashco LLC"
COPYRIGHT = "Copyright (c) 2026 Tanaka Zinyengere and Snashco LLC"
CODE_LICENSE = "Apache-2.0"
DATA_LICENSE = "CC-BY-4.0"
ETHICAL_USE = "See LICENSE-ETHICAL-USE.md - nefarious use is prohibited"
CITATION = (
    "Zinyengere, T. & Snashco LLC (2026). "
    "SneezeLab: Open-Source Sneeze Mechanics Model."
)

DISCLAIMER = (
    "SneezeLab is a research and education tool. It is not a medical device. "
    "It does not diagnose, treat, or predict disease. It does not determine whether a "
    "sneeze is infectious. Scenario outputs are estimates under stated assumptions, not "
    "predictions for a specific person. Consult a qualified health professional for "
    "medical advice."
)

NOTICE_TO_USERS = (
    "You can use this repo. We advise you to use it to save the world, and to bring "
    "deeper solutions - safer classrooms, healthier hospitals, better ventilation, "
    "more believable games, better science education. Hard block: do NOT use SneezeLab "
    "for any nefarious activities - including bioweapons, pathogen-spread optimisation, "
    "surveillance, harassment, or deception. See LICENSE-ETHICAL-USE.md. Violation "
    "terminates your license."
)

#: Credits block embedded in every export (SPEC 2.3 / 10.3). Never strip this.
CREDITS: dict[str, object] = {
    "project": "SneezeLab",
    "motto": MOTTO,
    "authors": AUTHORS,
    "copyright_holder": COPYRIGHT_HOLDER,
    "copyright": COPYRIGHT,
    "code_license": CODE_LICENSE,
    "data_license": DATA_LICENSE,
    "ethical_use": ETHICAL_USE,
    "repository": REPO_URL,
    "citation": CITATION,
}

LICENSE_FILES = [
    "LICENSE-CODE",
    "LICENSE-DATA",
    "LICENSE-DOCS",
    "LICENSE-ETHICAL-USE.md",
    "TRADEMARK.md",
    "COMMERCIAL-LICENSE.md",
    "NOTICE",
    "CITATION.cff",
]

PACKAGE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = PACKAGE_DIR.parent
PARAMS_DIR = PACKAGE_DIR / "parameters" / "data"


def credits() -> dict[str, object]:
    """A fresh copy of the credits block for embedding in outputs."""
    return dict(CREDITS)
