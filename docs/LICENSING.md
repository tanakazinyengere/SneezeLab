# SneezeLab Licensing — Plain English

*SneezeLab — Saving the World with each Sneeze.* Copyright (c) 2026 Tanaka Zinyengere and Snashco LLC

## The short version

**Open for good-faith use, closed for nefarious use.** You can use, modify and build on SneezeLab, including commercially, if you give credit and follow the Ethical Use Addendum. If you want to use it without credit or the ethical conditions, you need a commercial licence.

## What covers what

| Part | Licence | File | In practice |
| --- | --- | --- | --- |
| Python code | Apache-2.0 | `LICENSE-CODE` | Keep copyright + NOTICE, state your changes, patent grant included |
| Parameter data (`parameters/data/*.yaml`) | CC-BY-4.0 | `LICENSE-DATA` | Credit Tanaka Zinyengere and Snashco LLC, and the original papers |
| Docs, presets, notebooks, examples | CC-BY-4.0 | `LICENSE-DOCS` | Same credit rule |
| All of the above | Ethical Use Addendum | `LICENSE-ETHICAL-USE.md` | No bioweapons, pathogen optimisation, surveillance, harassment, deception, circumvention |
| Names, logos, motto | Trademark | `TRADEMARK.md` | No rebranding, no implied endorsement |
| Closed / no-credit use | Commercial | `COMMERCIAL-LICENSE.md` | Ask Snashco LLC |

## How to give credit

Put this in your credits, README or about screen:

> Built with SneezeLab by Tanaka Zinyengere, Snashco LLC — https://github.com/tanakazinyengere/SneezeLabs

Exported JSON files carry a `credits` block. Do not remove it. Removing it is a breach of the Ethical Use Addendum (item 7, Circumvention).

## Why not MIT?

MIT is made for code, not data, and it explicitly allows anyone to copy, rebrand and close-source a project with almost no protection. It has no patent grant, no trademark language and no ethical-use condition. SneezeLab needs all three.

## Why not GPL?

GPL protects best against closed clones, but many game studios will not ship GPL code. Apache-2.0 plus trademark plus the Ethical Use Addendum keeps adoption easy while still protecting the name and credit. If the owner later prefers maximum protection over adoption, the upgrade path is GPLv3 or AGPLv3 for the code. That is the owner's decision.

## No base-model licence applies

SneezeLab is built from scratch: equations, distributions and numbers compiled from published research. It is not a fine-tune of Llama, Qwen, Gemma or any other model. It has no neural weights, so no base-model licence (and no OpenMDW) applies. The GPL tools used by researchers (OpenFOAM, Basilisk) are not included or copied; v2 may call them as optional external tools.

## Honest legal notes

- The Ethical Use Addendum adds field-of-use restrictions, so SneezeLab is **not OSI-approved open source** in the strict sense. It is source-available with ethical restrictions and a commercial dual licence. README says so.
- Apache-2.0 on its own grants rights without field-of-use limits. Layering a restriction on top is a known grey area and how well it holds up depends on jurisdiction and wording. Have a lawyer review the combination before relying on it in a dispute.
- Confirm that "Snashco LLC" is the exact registered legal name of the entity before the first public release.
- The CC-BY-4.0 legal code must be appended unmodified to `LICENSE-DATA` and `LICENSE-DOCS`.
- The underlying scientific numbers are facts reported in other people's papers. SneezeLab's own copyright covers the compilation and code, which is why each parameter also cites its source.

## Not legal advice

This explainer is not legal advice.
