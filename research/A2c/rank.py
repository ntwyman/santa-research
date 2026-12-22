"""Whole-road pressure diagnostic. No prior target identities in the ranking."""
import csv
from hashlib import sha256
import json
from pathlib import Path

DATA = Path("data/santas_list_capacities.json")
UB = Path("data/ub_a2b.json")
V14 = Path("data/santa_v14.json")
PINS = {
    DATA: "1cd1b759724c427dc7e862612b41a649c463fb92ae15f810b9c856d7cc9f778f",
    UB: "efd2339af17f74f3f326f7c6da53c34665ce0ec49683e6964cf617c331457ca4",
    V14: "92bcaac968e045c4e2ddec5e376a47f62c58e578a0965d3275742feb3c656a25",
}


def read(path):
    raw = path.read_bytes()
    assert sha256(raw).hexdigest() == PINS[path]
    return json.loads(raw)


def inputs(path=UB):
    return read(DATA)["input"]["capacities"], sorted(read(path), key=max)


def profile(sizes, groups):
    opens = set(map(max, groups))
    assert len(opens) == len(groups)
    mass = count = 0
    sums = [0]
    for i in reversed(range(len(sizes))):
        mass += sizes[i]
        count += i in opens
        excess = count - (mass+99)//100
        assert excess >= 0
        sums.append(sums[-1]+excess)
    return [sums[-1]-v for v in reversed(sums)]


def ranking(sums, stride=1000):
    result = []
    for start in range(0, len(sums)-1, stride):
        end = min(start+stride, len(sums)-1)
        peak, neg = max((sums[i+100]-sums[i], -i) for i in range(start, end-99))
        result.append((peak, sums[end]-sums[start], -start, -neg))
    return {-s: (i, peak, total, at)
            for i, (peak, total, s, at) in enumerate(sorted(result, reverse=True),1)}


if __name__ == "__main__":
    ranks = [ranking(profile(*inputs(p))) for p in (UB, V14)]
    with open("/out/ranking.csv", "w") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(["block", "rank", "peak100", "total", "peak_at",
                      "v14_rank", "v14_peak100", "v14_total", "v14_peak_at"])
        for i in ranks[0]:
            out.writerow((i, *ranks[0][i], *ranks[1][i]))
    # Calibration only, read the already completed in-repo A2b experiment.
    old = json.loads(Path("experiments/E-A2b-window/audit.json").read_text())
    for w in old["changes"]:
        i = ((w["window"][0]+200)//1000)*1000
        print("calibration", i, "UB",ranks[0][i],"v14",ranks[1][i])
