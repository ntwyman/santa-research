# Provenance

Predecessor repositories are read-only evidence. Reference clones live outside this repo at
`~/agents/santa-research-refs/` (cloned from Nick's local checkouts, then checked out at the pins below).
Never commit to them.

| Reference | Path | Pinned revision | Note |
|---|---|---|---|
| santai main | refs/santai | `7faa387` | RD-009 pause; Round 7 LB, v14 handoff |
| santai POC gate | refs/santai-poc | `a25e14a` (branch `poc/gate-pooling-fix`, local only) | `poc/verify_gate.sh`, forced-pooling oracle. Also `d430b38` (poc/paseo-eval), `f13ffa7` (1k LB 115,251), `0769897` (review). Source: `~/agents/paseo-poc/santai`; never pushed |
| santa main | refs/santa | `4a98808` | v14 plan at tag `baseline-v14` = commit `f34703669f12d64955f05ce6fa08d53f8b15431a` |
| santa-orchestrator | `~/src/santa-orchestrator` origin/main | `f915992` | ADR 002 (`docs/adr-002-paseo-decision.md`) |

## Canonical artifacts (copied into `data/`)

| File | SHA-256 | Source |
|---|---|---|
| `data/santas_list_capacities.json` | `1cd1b759724c427dc7e862612b41a649c463fb92ae15f810b9c856d7cc9f778f` | santai `data/` @ 7faa387 |
| `data/santa_v14.json` | `92bcaac968e045c4e2ddec5e376a47f62c58e578a0965d3275742feb3c656a25` | santai `solutions/santa_v14.json`; byte-identical to santa `nick_twyman_solution.json` @ f3470366 |

Licences: santai/santa are Nick Twyman's repositories; data copied with attribution above.

## Compute

Image `santa-research-compute:1` built from `compute/Dockerfile` (base `python@sha256:632b142d…d0b2`,
clang 14.0.6, numpy 2.2.1, ortools 9.12.4544, highspy 1.9.0). Local image id
`sha256:a8caac3b803784ba92f49fe469fc7a6446b8d259897c4f87e17222dc317d6126`.
Run all solver computation via `compute/run.sh` (no network, read-only root, caps dropped,
default 2 CPUs / 4 GiB / 300 s wall).
