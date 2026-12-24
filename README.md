# santa-research

Research programme that certified the global optimum of the 300,000-item ordered capacitated partition problem in Santa's delivery puzzle.

## Result

| | |
|---|---|
| **Optimum** | **10,245,623,436 minutes** |
| Optimal plan | [`data/ub_a2b.json`](data/ub_a2b.json): 68,247 groups, sha256 `efd2339a…7ca4` |
| Instance | [`data/santas_list_capacities.json`](data/santas_list_capacities.json): n = 300,000, W = 100, L = 3, sha256 `1cd1b759…778f` |
| Certificate | [`research/A2e/certificate.md`](research/A2e/certificate.md), the "two-ceiling last-return" relaxation; reviewed version [`proof.md`](research/A2e/proof.md) |
| Write-up | [`reports/writeup.md`](reports/writeup.md) |

We inherited a plan costing 10,245,623,476 and a lower bound of 10,245,617,457, a gap of 6,019. The gap is now 0. The optimum is not claimed to be unique.

**Evidence.** The method was written by Codex.
- Independent proof and implementation reviews: Gemini (G3) and Claude (A1e).
- About 93,000 adversarial small-instance checks with no violation.
- An independent full replay (E007).
- An independent clean-room reimplementation from the certificate text, giving final difference 0 (A4).
- A sorry-free Lean 4 formalisation of the mathematical argument ([`formal/`](formal/)). It is conditional on the run's table semantics, which the two independent implementations cover.

Not fully machine-checked: Lean does not inspect the 4.66 × 10⁹-state run.

## Verify it yourself

```sh
# 1. The plan is valid and costs 10,245,623,436 (pure Python, no dependencies)
python3 -I validation/check.py data/santas_list_capacities.json data/ub_a2b.json

# 2. Replay the optimality certificate (~13 CPU-min; needs Docker, builds the pinned image first)
docker build -t santa-research-compute:1 compute
sh research/A2e/replay.sh /tmp/a2e-replay        # ends with: matched {... 'terminal': 0, 'J': 0}

# 3. Independent clean-room implementation: see experiments/E-A4-cleanroom/README.md

# 4. Lean proof (needs the prebuilt Mathlib in ~/src/mil; see formal/README.md)
cd formal && lake build && lake env lean Santa/Axioms.lean
```

## Repository map

| Path | Contents |
|---|---|
| `STATE.md` | Current checkpoint, evidence levels, agent ledger |
| `BLACKBOARD.md` | Hypotheses H0–H9, findings F1–F24, decisions D1–D16 |
| `GRAVEYARD.md` | Failed and superseded approaches, and when to revisit them |
| `PROVENANCE.md` | Pinned predecessor revisions and artifact hashes |
| `reports/` | Cycle reports and the write-up |
| `research/<agent>/` | Each specialist's notes, proofs and code |
| `experiments/<id>/` | Experiment records: command, resources, result, hashes |
| `validation/check.py` | Trusted independent plan checker |
| `tools/` | Exact oracle, Round 7 engines, LP certificate checker |
| `compute/` | Pinned Docker image and sandbox runner (no network) |
| `formal/` | Lean 4 formalisation |
| `assignments/` | Briefs given to each specialist |

Predecessor repositories (`ntwyman/santai`, `ntwyman/santa`) were used as read-only evidence. External reference plans were never adopted or committed (see E002 and decision D3).
