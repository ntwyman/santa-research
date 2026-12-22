"""Run one untrusted integer-bound CLI per case. Any mismatch aborts the run."""

import argparse
import json
import os
import re
import subprocess
import sys

from cases import suite
from exact import solve


class Violation(ValueError):
    pass


def run(command, sizes, timeout=5):
    payload = " ".join(map(str, (len(sizes), *sizes))) + "\n"
    try:
        return subprocess.run(command, input=payload.encode(), capture_output=True,
                              env=dict(os.environ, R7_POOL="1"), timeout=timeout)
    except (subprocess.TimeoutExpired, OSError) as exc:
        raise Violation(f"{command} failed on {sizes}: {exc}") from exc


def check(command, sizes, optimum, groups, *, marker=False, forced=False):
    result = run(command, sizes)
    if result.returncode or not re.fullmatch(rb"\s*[+-]?[0-9]+\s*", result.stdout):
        raise Violation(f"{command} on {sizes}: exit {result.returncode}, "
                        f"out={result.stdout[:160]!r} err={result.stderr[:160]!r}")
    bound = int(result.stdout)
    if bound > optimum:
        raise Violation(f"{command} LB {bound} > OPT {optimum} for {sizes}, witness {groups}")
    if (marker or forced) and (result.stderr.strip(b"P") or (forced and not result.stderr)):
        raise Violation(f"{command} missing or invalid R7_POOL marker on {sizes}: "
                        f"{result.stderr[:160]!r}")
    return bound, result.stderr


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--marker", action="store_true",
                        help="require levels P markers on forced cases at K=1,2,4")
    parser.add_argument("--stdin", action="store_true", help="check one n sizes... case")
    parser.add_argument("binary")
    parser.add_argument("K", type=int)
    parser.add_argument("H", type=int)
    parser.add_argument("C", type=int)
    args = parser.parse_args()
    command = [args.binary, *map(str, (args.K, args.H, args.C))]
    if args.stdin:
        n, *sizes = map(int, sys.stdin.read().split())
        if n != len(sizes):
            raise ValueError("incorrect input length")
        cases = [("stdin", sizes, 0)]
    else:
        cases = suite()
    counts = dict(cases=0, tight=0, marked=0)
    for family, sizes, _ in cases:
        optimum, groups = solve(sizes)
        forced = args.marker and family == "forced" and args.K in (1, 2, 4)
        bound, err = check(command, sizes, optimum, groups, marker=args.marker, forced=forced)
        counts["cases"] += 1
        counts["tight"] += bound == optimum
        counts["marked"] += bool(args.marker and err)
        if args.stdin:
            counts.update(bound=bound, optimum=optimum, witness=groups)
    print(json.dumps(counts))


if __name__ == "__main__":
    try:
        main()
    except Violation as exc:
        sys.exit(str(exc))
