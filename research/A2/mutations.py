"""Two intentionally unsafe controls in scratch copies of levels.cpp."""

from pathlib import Path
import sys

source = (Path(sys.argv[1]) / "levels.cpp").read_text()
for name, before, after in [
    ("drop", "int cut=states[k-1].cost;", "states.resize(k); return; int cut=states[k-1].cost;"),
    ("stay", "if(rise && slack+100*", "if(false && rise && slack+100*"),
]:
    if source.count(before) != 1:
        raise ValueError(f"unexpected source at {before}")
    Path(f"/tmp/{name}.cpp").write_text(source.replace(before, after))
