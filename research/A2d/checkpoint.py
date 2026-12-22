"""Snapshot complete CSV records and in-container timing receipts, including pre-pause jobs."""
import csv
from decimal import Decimal
from pathlib import Path
import re

root = Path("experiments/E-A2d")
out = root / "local"
records = []
for path in sorted(out.glob("*.log")):
    matches = re.findall(r"^wall ([\d.]+) CPU ([\d.]+) rc (-?\d+)$", path.read_text(), re.M)
    if matches:
        assert len(matches) == 1
        records.append((path.stem, *matches[0]))
    else:
        print("Uncharged (running or missing timing)", path.name)
with (root / "runs.csv").open("w") as f:
    rows = csv.writer(f, lineterminator="\n")
    rows.writerow(["run", "wall_s", "cpu_s", "rc"])
    rows.writerows(records)
spent = sum(Decimal(r[2]) for r in records)
print("CPU seconds recorded", spent, "remaining", 8400 - spent)
for path in sorted(out.glob("*.csv")):
    data = path.read_bytes()
    data = data[:data.rfind(b"\n")+1]
    if data:
        dest = root / path.name
        if dest.exists():
            assert data.startswith(dest.read_bytes()), path
        dest.write_bytes(data)
        print(path.stem, len(data.splitlines()) - 1)
