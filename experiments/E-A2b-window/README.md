# E-A2b-window · Six exact v14 re-optimisations

**H4 supported.** A plan constructed from v14 improves the verified cost
by 40 minutes under the original global objective. Each freed set has
275 to 333 groups. The bounds on simultaneous residuals and excess are
explicit search restrictions. See the [method and negative results](../../research/A2b/README.md),
[initial plan](../../research/A2b/plan.md) and [edit audit](audit.json).
Only the Research Lead promotes the candidate.

## Provenance and parameters

Based on `ecee12c` on branch `a2b-window`. Candidate generator at
`bef311a82918d53b6abd627ac09d935deb7386cb`, tests at `5ac7796`,
candidate at `b16a5a3`, edit audit at `4bd4ce1`, replay at
`0f84afcd0ccf46a7f2dae80ee324e8c544a19bb4`, extra group-count check at
`6cd2c26`. Uses only the canonical
input and v14. D3 permits the E002 target locations 0, 46k, 59k, 111k,
125k and 202k. External plan files were never accessed. The algorithm
uses the idea of 5 and 10 unit reservations from santai at `7faa387`.
All implementation here was written for this worktree.

Each target expands to [target−200, target+1200), clipped at zero.
Free all members of v14 groups whose maximum is in the interval. Keep
every other group unchanged, including its unused space. Cost is
4 + original maximum per group, W=100, L=3. No renumbering. All six
searches start from the same v14, then [solve.py](../../research/A2b/solve.py)
combines only disjoint improvements. The generator is deterministic.
Tiny randomized tests use seed 1441.

| Window | D | E | Volume base used by DP | Selected excess | Gain |
|---|---:|---:|---:|---:|---:|
| [0,1200) | 9 | 2 | 161090 | 169 | 3 |
| [45800,47200) | 12 | 4 | 15070193 | 254 | 4 |
| [58800,60200) | 12 | 4 | 19334077 | 267 | 6 |
| [110800,112200) | 12 | 4 | 36903567 | 242 | 16 |
| [124800,126200) | 12 | 4 | 38155173 | 247 | 8 |
| [201800,203200) | 15 | 3 | 67440469 | 318 | 3 |

The head base uses actual item sizes. The other bases charge packets of
five twos at their farthest member. They are conditional accounting
terms, with no claim of a new global LB. Compare only the reconstructed
charge (base plus excess) against the old charge for exactly these items.

## Reproduce

From the worktree root, use a new output directory. The image runs as
UID 65534. Grant write access only on that scratch directory.

```sh
out="$PWD/experiments/E-A2b-window/local/reproduce"
mkdir -p "$out"
chmod 777 "$out"
compute/run.sh "$PWD" "$out" 'python research/A2/measure.py sh research/A2b/replay.sh'
```

The [replay script](../../research/A2b/replay.sh) builds both C++ programs
with `clang++ -std=c++17 -Wall -Wextra -O3` and assertions enabled. It
runs 90 small full-window comparisons and 140 spare-capacity comparisons
with exhaustive assignments on gapped indices, reconstructs the six
replacements, compares the entire generated file to the committed one,
then runs the independent validator and edit audit. To evaluate another
neighborhood inside the same container after building, use
`python research/A2b/solve.py a,b,D,E` with numerical arguments, for
example `python research/A2b/solve.py 111700,112100,8,3`. The prefix
solver applies for a=0. The other solver requires full v14 groups.

## Verification

The trusted checker ran unmodified inside Docker. Its exact command was

```sh
python3 -I validation/check.py data/santas_list_capacities.json candidates/a2b.json
```

Exit status 0. Full stdout follows.

```json
{"plan_sha256": "efd2339af17f74f3f326f7c6da53c34665ce0ec49683e6964cf617c331457ca4", "data_sha256": "1cd1b759724c427dc7e862612b41a649c463fb92ae15f810b9c856d7cc9f778f", "n": 300000, "W": 100, "L": 3, "groups": 68247, "cost": 10245623436, "volume_lb": 10245575846, "total_size": 6824638}
```

The original `data/santa_v14.json` SHA-256 is
`92bcaac968e045c4e2ddec5e376a47f62c58e578a0965d3275742feb3c656a25`.
The [candidate](../../candidates/a2b.json) is the required full artifact.
The edit receipt SHA-256 is
`ce8f13541c7df43d1ea92b1b0a73c3d9628784963683618ddebf0bcc89646f1f`.
An interim 22-minute saving was checked separately, SHA-256
`c15aa90ffe18c5069dc8e2e92218bc2d94ebfae526ce927c84d7ffc45d25e32b`.
Pilot and per-window outputs remain local and excluded from Git.

## Resources

All runs used `compute/run.sh` with image `santa-research-compute:1`,
no network, 2 CPUs, 4 GiB, 300 s wall limit. The A2 timing wrapper sums
its own CPU and waited descendants' user and system CPU and measures
elapsed time with a monotonic clock inside the container. The table
includes compilation, diagnostics and unsuccessful trials.

| Docker run in order | CPU s | Wall s |
|---|---:|---:|
| v14 waste and 40-group profiles | 0.1317 | 0.1189 |
| First target D=5,6 and E=2, physical and relaxed | 0.9073 | 0.8959 |
| First target D=7,8, varying E and endpoints | 9.3968 | 9.3857 |
| Five full targets D=7,8 and E=3, interim check | 18.8606 | 18.8587 |
| v14 packet profile at each full target | 0.1334 | 0.1217 |
| D=15 and E=2 except E=3 at 202k | 10.5706 | 10.5632 |
| D=15 and E=3 at the four other full targets | 25.0932 | 25.0856 |
| Overflow relaxation D=15 and E=3 at all full targets | 53.9313 | 53.9234 |
| Head D=7, E=1,2 and multiple endpoints | 4.5007 | 4.4923 |
| 125k and 46k D=12, E=4 plus head (9,2) and (8,3) | 74.2054 | 74.2108 |
| Tiny tests and remaining three selected full windows | 57.0882 | 57.0736 |
| Assembly | 0.1959 | 0.1868 |
| Independent full validation | 0.2006 | 0.1906 |
| 202k (15,4) and head (9,3) sensitivity | 127.1829 | 127.1866 |
| Edit audit | 0.1587 | 0.1467 |
| Clean reconstruction, tests, byte comparisons and validator | 98.2165 | 98.2141 |
| Additional group-count audit and receipt comparison | 0.1751 | 0.1633 |
| **Total** | **480.9489** | **480.8179** |

The clean replay reproduced the plan and edit receipt byte for byte.
The final extra check in [audit.py](../../research/A2b/audit.py)
excludes an additional group by raw suffix volume plus the minimum
index charge in each full window and reproduced the same edit receipt.
The total is below the assignment's 720 CPU s budget.
