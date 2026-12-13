# Contributing to SneezeLab

*Saving the World with each Sneeze.* Copyright (c) 2026 Tanaka Zinyengere and Snashco LLC

Thank you for helping. Contributions are welcome if they follow these rules.

## Before you start

- Read `README.md`, `LICENSE-ETHICAL-USE.md`, `TRADEMARK.md` and `docs/LICENSING.md`.
- By submitting a contribution you agree it is licensed under the same terms as the part you change (Apache-2.0 for code, CC-BY-4.0 for data and docs) and is bound by the Ethical Use Addendum.
- Do not submit code copied from GPL projects (OpenFOAM, Basilisk, Holzmann case files).

## Rules

1. **Cite everything.** A new parameter needs: value, unit, source, source URL, population, n, method, uncertainty, valid range, last reviewed, and `source_verified`.
2. **Distributions, not point estimates.** Every output that varies must report percentiles.
3. **Label provenance.** Mark heuristic or placeholder values as such.
4. **No health claims.** No diagnosis, infection prediction, or "safe distance" guarantees.
5. **No audio or personal data** in the core.
6. **Reproducible.** Thread `rng` through all sampling.
7. **Keep credits.** Every `.py` gets the header, every parameter YAML gets the header, every export keeps the credits block.
8. **Tests.** `pytest`, `ruff check`, `mypy` and `sneezelab validate` must pass. Coverage at least 80 % for `simulation`, `puff`, `droplets`, `airflow`.

## Pull requests

State what changed, which source supports it, and which validation checks you ran. Changes to parameters must update `docs/PARAMETERS.md` and the validation notes.

## Reporting misuse

If you see SneezeLab used for something prohibited by the Ethical Use Addendum, open an issue at https://github.com/tanakazinyengere/SneezeLabs.
