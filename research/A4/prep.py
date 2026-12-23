"""Write the text input for cert.cpp: sizes and incumbent group maxima.
Usage: python3 -I prep.py SIZES.json PARTITION.json OUT.txt
The partition is checked here only for coverage and capacity (the trusted
checker is validation/check.py); F(U) is printed for reference."""
import json, sys

def main(sizes_path, part_path, out_path):
    d = json.load(open(sizes_path))
    sizes = d["input"]["capacities"] if isinstance(d, dict) else d
    groups = json.load(open(part_path))
    n = len(sizes)
    seen = [False] * n
    for g in groups:
        assert g and sum(sizes[i] for i in g) <= 100
        for i in g:
            assert type(i) is int and 0 <= i < n and not seen[i]
            seen[i] = True
    assert all(seen)
    with open(out_path, "w") as f:
        f.write(f"{n}\n{' '.join(map(str, sizes))}\n{len(groups)}\n")
        f.write(" ".join(str(max(g)) for g in groups) + "\n")
    print("n", n, "groups", len(groups), "F(U)", sum(4 + max(g) for g in groups))

if __name__ == "__main__":
    main(*sys.argv[1:4])
