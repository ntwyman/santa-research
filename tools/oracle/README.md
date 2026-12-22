# Small ordered partition oracle

Use `solve(sizes, W=100, L=3)` in [exact.py](exact.py) for a cost and
partition, `score` to verify a local partition, and `enumerate_optimum`
for a second calculation on very small cases. Inputs are nonnegative Python
integers, including zero. An item above capacity raises `ValueError`.
Indices in the answer start at zero. Set `L=3+a` for a slice at offset
`a` when original indices determine the charge. The subset solver is
exponential. The tests use up to 14 items for it and eight for enumeration.

[certify.py](certify.py) offers a separate exact check given a proposed
partition. It raises if there is any strictly cheaper solution. Large
instances with much more than the suffix floor can exhaust memory.

## Testing another bound

Run from the repository root. Place the source inside this worktree and
adapt the compile command. The binary receives integer arguments K H C
and one line containing n followed by the sizes. The objective for this
protocol is always standalone W=100 and L=3.

```sh
compute/run.sh "$PWD" "$PWD/.oracle-out" '
  clang++ -O3 -std=c++17 candidate.cpp -o /tmp/candidate &&
  python tools/oracle/check.py /tmp/candidate 1 4 4
'
```

The default deterministic suite in [cases.py](cases.py) covers 600 distinct
small inputs. Add `--marker` before the executable for levels-compatible
stderr. This requires P on the forced cases for K in {1,2,4} and accepts
only sequences of P elsewhere. For one case use, inside the container,

```sh
echo '4 55 60 40 45' | python tools/oracle/check.py --stdin /tmp/candidate 1 4 4
```

Each invocation sets `R7_POOL=1`, checks the exit code and a single decimal
integer on stdout, and stops on timeout, protocol error or any bound above
the exact optimum. A failure includes the input and, for an overestimate,
a feasible witness. Inputs outside an engine's stated assumptions need
separate interpretation. Run tests in the container with
`python -m unittest discover -s tools/oracle -v`.

The [R7 replay](../../experiments/E-A2-oracle/README.md) adds longer
certified instances, path instrumentation, differential checks and
deliberately broken variants. See the [report](../../research/A2/report.md)
for the algorithms and evidence limits.
