"""Positive and endpoint controls on v14 only, excluded from the UB sweep."""
import csv
import os
from pathlib import Path

from rank import inputs, profile, ranking, V14
from sweep import FIELDS, OUT, solve


if __name__ == "__main__":
    sizes, groups = inputs(V14)
    leaders = list(map(max, groups))
    rank = ranking(profile(sizes,groups))[111000][0]
    with (OUT/"control.csv").open("w") as f:
        writer = csv.DictWriter(f, FIELDS, lineterminator="\n")
        writer.writeheader()
        for engine in ["tight", "a2b"]:
            if engine == "a2b":
                os.replace("/tmp/ref", "/tmp/window")
            for a, b, gain in [(111000,112000,0), (111700,112100,16)]:
                row = solve("v14",engine,(rank,111000,a,b,8,3),sizes,groups,leaders)
                print(engine, a, row["old"], row["new"], row["gain"], flush=True)
                assert row["gain"] == gain
                writer.writerow(row)
