# E001 — Independent replay of inherited Round 7 reservation LB

- **Hypothesis:** santai Round 7 calculators reproduce LB 10,245,617,457 on the canonical data (K=2048, H=4, C=4).
- **Source:** santai @ `7faa387` (read-only ref clone). Sources: `solvers/experiments/lead/r6/audit.cpp` sha256 e7a5cbf3…01ee, `solvers/experiments/math/r7/levels.cpp` sha256 5a152283…f480.
- **Command:** `WALL=1500 compute/run.sh refs/santai OUT 'cp -r /work /tmp/w && cd /tmp/w && clang++ -std=c++17 -O3 … && python3 -m solvers.experiments.lead.r7.verify'` (round7.sh minus its `unittest discover`, whose 4 failures are old controller git-publication tests needing git; not scientific).
- **Environment:** image santa-research-compute:1 (clang 14.0.6, Python 3.12), no network, 2 CPU / 4 GiB.
- **Resources:** 380 CPU-s total (audit full 191.1 s, levels full 175.1 s).
- **Result:** both engines: 100→941, 1k→115,237, 10k→11,271,241, **300k→10,245,617,457**; 58 exact-oracle checks passed; metadata assertions (round7.json, incumbent_metadata.json) passed.
- **Verifier status:** implementation reproducibility CONFIRMED in a new environment/compiler. This is *not* a proof review; the bound remains un-accepted pending A1 audit and A2 adversarial testing.
- **Limitations:** both engines come from the same authoring project and share the same relaxation design; agreement checks arithmetic, not the validity of the relaxation.
