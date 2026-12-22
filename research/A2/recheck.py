"""Independent all-case optimality and receipt consistency check, in Docker."""

from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path

from certify import certify


def require(test, *details):
    if not test:
        raise ValueError(details)


def main():
    root = Path("/out")
    report = json.loads((root / "summary.json").read_bytes())
    for filename in ("cases.jsonl", "results.jsonl"):
        digest = sha256((root / filename).read_bytes()).hexdigest()
        require(digest == report["hashes"][filename], "wrong hash", filename)
    cases = [json.loads(line) for line in (root / "cases.jsonl").read_bytes().splitlines()]
    require(len(cases) == report["cases"], "case count")
    require(Counter(row[0] for row in cases) == report["families"], "families")
    volumes = []
    for idx, (_, sizes, value, groups) in enumerate(cases):
        require(certify(sizes, groups) == value, "certificate", idx)
        volumes.append(sum((4 if not i else 1) * ((sum(sizes[i:])+99)//100)
                           for i in range(len(sizes))))
    hits = [set() for _ in cases]
    counters = defaultdict(Counter)
    seen = set()
    with (root / "results.jsonl").open() as rows:
        for line in rows:
            idx, cfg, bound, pools, events = json.loads(line)
            config = "/".join(map(str, cfg))
            require(0 <= idx < len(cases) and (idx, config) not in seen, idx, cfg)
            seen.add((idx, config))
            family, sizes, value, _ = cases[idx]
            require(volumes[idx] <= bound <= value, "value", idx, cfg)
            require(("P" in events) == (pools > 0), "pool", idx, cfg)
            if family == "forced" and cfg[0] <= 4:
                require(pools > 0, "forced", idx, cfg)
            if "M" in events:
                require(len(sizes) >= 11 and (sum(sizes)+99)//100 + cfg[1]-1 >= 11,
                        "slot merge without room for eleven openings", idx, cfg)
            if "T" in events or "F" in events:
                require(sizes.count(2) >= 9, "split minima before five pairs", idx, cfg)
            require("Z" not in events or "E" in events, "exit", idx, cfg)
            require("B" not in events or "P" in events, "bucket", idx, cfg)
            hits[idx].update(events)
            counters[config].update(events)
            counters[config]["trims"] += pools
            counters[config]["tight"] += value == bound
    require(len(seen) == len(cases)*len(report["configs"]), "missing comparisons")
    require(counters == report["configs"], "config counts")
    require(Counter(e for row in hits for e in row) == report["union"], "coverage")
    print(f"Verified {len(cases)} residual certificates and {len(seen)} rows")


if __name__ == "__main__":
    main()
