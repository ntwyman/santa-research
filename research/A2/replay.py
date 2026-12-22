"""A2 differential replay. Only run through compute/run.sh, see README."""

from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import re
import sys

from cases import DATA, OUTSIDE, SEED, split_cases, suite
from certify import certify
from check import Violation, check, run
from exact import enumerate_optimum, score, solve

# These three modules are staged from the pins by stage.sh.
from exact_small import solve_exact
from exact_window import brute_force_opt
from problem import Instance

OUT = Path("/out")
CONFIGS = [(k, 4, 4) for k in (1, 2, 4, 2048)] + [
    (4, 3, 3), (4, 4, 3), (4, 5, 3), (4, 5, 4), (4, 5, 5)]
EVENTS = "PBDMEZTF"


def require(test, *details):
    if not test:
        raise ValueError(details)


def encode(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":")) + "\n"


def compare_santai(sizes, opt, W=100, L=3):
    other, witness = solve_exact(Instance(sizes, W, L))
    require(other == score(sizes, witness, W, L) == opt, "santai", sizes, W, L, other, opt)


def prepare(stage, report):
    items = json.loads(DATA.read_bytes())["input"]["capacities"]
    cases = []
    offsets = []
    counts = Counter()
    for family, sizes, a in suite():
        value, groups = solve(sizes)
        compare_santai(sizes, value)
        counts["santai"] += 1
        if len(sizes) <= 8:
            brute = enumerate_optimum(sizes)
            other = brute_force_opt(sizes)
            require(brute == other == value, "enumeration/santa", sizes, brute, other, value)
            counts["enumeration_and_santa"] += 1
        cases.append((family, sizes, value, groups))
        if a:
            shifted, plan = solve(sizes, L=3+a)
            compare_santai(sizes, shifted, L=3+a)
            require(shifted == score(sizes, plan) + a*len(plan), "offset", a)
            offsets.append([a, value, shifted, len(plan)])
    for W, L, sizes in [(1, 0, (0, 1, 0)), (97, 7, (1, 96, 0, 53, 44)),
                        (100, 3, (0,)*8), (1000, 10**25, (0, 997, 3, 17))]:
        value, _ = solve(sizes, W, L)
        require(enumerate_optimum(sizes, W, L) == value, sizes)
        compare_santai(sizes, value, W, L)
        counts["general_santai_and_enumeration"] += 1
    for sizes, groups in split_cases():
        cases.append(("split", sizes, certify(sizes, groups), groups))
    for row in json.loads((stage / "fixtures-slices.json").read_bytes()):
        if row["opt"] - row["fluid"] > 5:
            continue
        sizes = tuple(row["weights"])
        a, b = map(int, row["alphabet"].split()[1].split("-"))
        require(tuple(items[a:b+1]) == sizes, "slice", row["id"])
        groups = row["plan"]
        opt = certify(sizes, groups)
        require(row["opt"] == opt, "santa fixture", row["id"], opt)
        cases.append(("fixture", sizes, opt, groups))
    require(len(set(c for _, c, _, _ in cases)) == len(cases), "duplicate cases")
    report.update(cases=len(cases), cross_checks=counts, offsets=offsets,
                  families=Counter(f for f, *_ in cases))
    (OUT / "cases.jsonl").write_text("".join(map(encode, cases)))
    return cases


def negative_controls(cases):
    controls = []
    for family, sizes, value, groups in cases:
        if family == "exit":
            h = {8: 3, 10: 4, 13: 5}[len(sizes)]
            command = ["/tmp/stay", "4", str(h), str(h)]
        elif family == "history-trap":
            command = ["/tmp/drop", "1", "4", "4"]
        else:
            continue
        try:
            check(command, sizes, value, groups)
        except Violation as exc:
            require(f"> OPT {value} " in str(exc), "mutant did not give an integer excess", exc)
            controls.append(str(exc))
        else:
            raise ValueError(("missed unsafe variant", command, sizes))
    require(len(controls) == 4, "incomplete mutation controls")
    return controls


def outside():
    # Only check the CLI boundary. No LB statement for these cases.
    for sizes in OUTSIDE:
        for name in ("levels", "audit"):
            result = run(["/tmp/" + name, "1", "4", "4"], sizes)
            require(result.returncode == 1 and not result.stdout, "outside stated assumptions",
                    sizes, name, result.returncode, result.stdout)
    return 2*len(OUTSIDE)


def replay_one(case, cfg):
    family, sizes, opt, groups = case
    suffix = list(map(str, cfg))
    forced = family == "forced" and cfg[0] <= 4
    def evaluate(name, marker=False):
        command = ["/tmp/" + name, *suffix]
        return check(command, sizes, opt, groups, marker=marker, forced=marker and forced)

    value, native = evaluate("levels", marker=True)
    audit, err = evaluate("audit")
    traced, markers = evaluate("levels-trace")
    audit_traced, other = evaluate("audit-trace")
    require(value == audit == traced == audit_traced and not err,
            "outputs", cfg, sizes, value, audit, traced, audit_traced, err)
    require(re.fullmatch(rb"P*D?M?E?Z?B?T?F?", markers) and markers == other
            and markers.count(b"P") == len(native),
            "coverage", cfg, sizes, native, markers, other)
    return value, len(native), "".join(ch for ch in EVENTS if ch.encode() in markers)


def main(stage):
    report = dict(seed=SEED)
    cases = prepare(stage, report)
    report["mutants_rejected"] = negative_controls(cases)
    report["outside_rejections"] = outside()
    print("oracle and negative controls", report, flush=True)
    hits = [set() for _ in cases]
    full = {}
    with (OUT / "results.jsonl").open("w") as rows:
        for cfg in CONFIGS:
            key = "/".join(map(str, cfg))
            stats = Counter()
            for idx, case in enumerate(cases):
                family, sizes, opt, _ = case
                value, pools, events = replay_one(case, cfg)
                rows.write(encode([idx, cfg, value, pools, events]))
                stats.update(events)
                stats["tight"] += value == opt
                stats["trims"] += pools
                hits[idx].update(events)
                if family == "history-trap" or family in ("exit", "merge") and cfg[1:] == (
                        {8: 3, 10: 4, 13: 5}[len(sizes)],)*2:
                    report.setdefault("examples", []).append([idx, key, value, opt, events])
            full[key] = stats
            print(key, stats, flush=True)
    report["configs"] = full
    report["union"] = Counter(e for row in hits for e in row)
    for event in EVENTS:
        require(report["union"][event] > 0, "missing event", event)
    report["hashes"] = {p.name: sha256(p.read_bytes()).hexdigest() for p in
                        (OUT / "cases.jsonl", OUT / "results.jsonl", DATA, *sorted(stage.glob("*.*")))}
    (OUT / "summary.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print("union", report["union"], flush=True)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
