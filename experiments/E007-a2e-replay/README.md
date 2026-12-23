# E007 — Lead replay of A2e two-ceiling run (H9) from scratch

- Command: `sh research/A2e/replay.sh /tmp/sr-out/a2e-replay` from main @ 0aa3448 (A2e sources @ ec49dde), sandbox 1 CPU / 2g.
- Result: `compare.py` → matched {'rows': 4,662,310,653, 'peak': 1,412,903, 'merges': 89, 'cuts': 22,824, 'terminal': 0, 'J': 0}.
  Final difference 0 (claimed LB = F(U) = 10,245,623,436). Row boundaries differ from the author's CSV
  (checkpoint batching), aggregates identical. Replay CSV sha256 b0c2268e…207e (not committed; author CSV b740837e4a42e083fc0c04f099a2563796440cf4c084a403a127dd73ed1df60b; earlier abbreviation "…0b1d" was a lead transcription error, caught by A2f).
- Status: **reproducibility only** — same author's code. Does not validate the proof or the implementation.
- CPU ≈ 13 min.
