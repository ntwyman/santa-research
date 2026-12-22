"""Audit a run, check disjointness on immutable old ranks and emit any improved UB."""
import argparse
from bisect import bisect_left
from collections import Counter
import csv
from hashlib import sha256
import json
from pathlib import Path
from statistics import mean, median
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "A2c"))
from rank import inputs, V14
from combine import cost, select

ROOT = Path("experiments/E-A2d")
OUT = Path("/out")
KNOWN = json.loads(Path("experiments/E-A2b-window/audit.json").read_bytes())["changes"]


def read(folder, name):
    with (folder / (name + ".csv")).open() as f:
        return list(csv.DictReader(f))


def compare():
    def stable(folder, name):
        return [{k:v for k, v in r.items() if k not in ("cpu_s", "wall_s")}
                for r in read(folder, name)]
    for name in ("controls", "control5", "shift1", "retry1", "aligned2", "shift2"):
        assert stable(OUT, name) == stable(ROOT, name), name
    print("All non-timing fields match the recorded rows")


def check_row(r, s, groups, leaders, d, patches):
    a, b, lo, hi, old, new, gain, slack = (int(r[k]) for k in
        ("a", "b", "lo", "hi", "old", "new", "gain", "slack"))
    assert 0 <= a < b <= len(s)
    assert (lo, hi) == (bisect_left(leaders, a), bisect_left(leaders, b))
    part = groups[lo:hi]
    members = sorted(i for g in part for i in g)
    assert len(part) == int(r["groups"]) and len(members) == int(r["items"])
    assert 100 * len(part) - sum(s[i] for i in members) == slack >= 0
    assert (int(r["D"]), int(r["E"])) == ((9, 2) if slack else (d, 4))
    assert cost(part) == old and old - new == gain >= 0 and new >= int(r["base"])
    assert float(r["cpu_s"]) > 0 and float(r["wall_s"]) > 0
    assert r["status"] in ("tie", "fallback", "gain")
    digest = r["patch_sha256"]
    assert (gain > 0) == (r["status"] == "gain") == bool(digest)
    if gain and patches:
        raw = (OUT / (digest + ".json")).read_bytes()
        assert sha256(raw).hexdigest() == digest
        result = json.loads(raw)
        assert sorted(i for g in result for i in g) == members
        assert all(g and sum(s[i] for i in g) <= 100 for g in result)
        assert cost(result) == new


def summary(name, rows):
    times = [float(r["cpu_s"]) for r in rows]
    saving, _ = select(rows)
    print(name, len(rows), dict(Counter(r["status"] for r in rows)),
          "cpu_s %.6f mean %.4f median %.4f max %.4f" %
          (sum(times), mean(times), median(times), max(times)),
          "disjoint savings", saving, "per CPU-min %.6f" % (60*saving/sum(times)))


def audit(folder, partial):
    s, prior = inputs(V14)
    leaders = list(map(max, prior))
    for name, engine in (("controls", "a2c"), ("control5", "five")):
        controls = read(folder, name)
        assert len(controls) == len(KNOWN) == 6
        for r, c in zip(controls, KNOWN):
            assert r["phase"] == "controls" and r["engine"] == engine
            assert [int(r[k]) for k in ("a", "b")] == c["window"]
            assert [int(r[k]) for k in ("lo", "hi")] == c["group_ranks"]
            assert int(r["old"]) == c["old"] and int(r["gain"]) >= c["gain"]
            check_row(r, s, prior, leaders, 15, folder == OUT)
        summary(name, controls)
    s, groups = inputs()
    leaders = list(map(max, groups))
    assert len(s) == 300000 and len(groups) == 68247 and cost(groups) == 10245623436
    records = []
    for phase in ("shift1", "aligned2", "shift2"):
        width = 1000 * int(phase[-1])
        rows = read(folder, phase)
        endpoint = rank = 0
        for j, r in enumerate(rows):
            assert r["phase"] == phase and int(r["width"]) == width
            assert r["engine"] in ("a2c", "five")
            step = width//2 if j == 0 and phase.startswith("shift") else width
            assert int(r["a"]) == endpoint and int(r["lo"]) == rank
            endpoint = min(len(s), endpoint + step)
            assert int(r["b"]) == endpoint
            rank = int(r["hi"])
            check_row(r, s, groups, leaders, 12 if width == 1000 else 15, True)
        if not partial or phase == "shift1":
            assert (endpoint, rank) == (len(s), len(groups))
            assert sum(int(r["items"]) for r in rows) == len(s)
            assert sum(int(r["old"]) for r in rows) == cost(groups)
        summary(phase, rows)
        records.extend(rows)
        if phase == "shift1":
            retries = read(folder, "retry1")
            originals = [r for r in rows if r["status"] == "fallback"]
            assert len(retries) == len(originals)
            for r, first in zip(retries, originals):
                assert all(r[k] == first[k] for k in ("phase","width","a","b","lo","hi","old"))
                check_row(r, s, groups, leaders, 15, True)
            summary("retry1", retries)
            records.extend(retries)
    for width in ("1000", "2000"):
        summary(width, [r for r in records if r["width"] == width])
    saving, indexes = select(records)
    result = []
    end = 0
    for i in indexes:
        r = records[i]
        lo, hi = int(r["lo"]), int(r["hi"])
        assert lo >= end
        result.extend(groups[end:lo])
        result.extend(json.loads((OUT / (r["patch_sha256"] + ".json")).read_bytes()))
        end = hi
        print("selected", r["phase"], r["a"], r["b"], r["gain"], r["patch_sha256"])
    result.extend(groups[end:])
    assert cost(result) == cost(groups) - saving
    if saving and not partial:
        (OUT/"a2d.json").write_text(json.dumps(result, separators=(",", ":")) + "\n")
    print("partial" if partial else "complete", "saving", saving, "cost", cost(result))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--recorded", action="store_true", help="audit published rows without v14 patch files")
    parser.add_argument("--partial", action="store_true", help="allow prefixes of the two larger grids")
    parser.add_argument("--compare", action="store_true", help="compare replay to published rows")
    args = parser.parse_args()
    audit(ROOT if args.recorded else OUT, args.partial)
    if args.compare:
        compare()
