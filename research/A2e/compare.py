"""Compare two split runs independently of timing and checkpoint boundaries."""
import csv
from pathlib import Path
import sys


def signature(path):
    with Path(path).open() as f:
        blocks = list(csv.DictReader(f))
    i, total, peak, merged, cuts = 300000,0,0,0,0
    for r in blocks:
        assert i == int(r['hi'])
        i = int(r['lo'])
        assert i < int(r['hi'])
        assert int(r['dropped_D']) == int(r['dropped_E']) == 0
        assert int(r['cuts']) >= cuts
        cuts = int(r['cuts'])
        total += int(r['rows'])
        peak = max(peak,int(r['peak']))
        merged += int(r['merges'])
    assert i == 0
    return dict(rows=total,peak=peak,merges=merged,cuts=cuts,
                terminal=int(blocks[-1]['min_delta']),J=int(blocks[-1]['ceiling']))


if __name__ == '__main__':
    reference = signature('experiments/E-A2e/split20000.csv')
    new = signature(sys.argv[1])
    assert new == reference, (new,reference)
    print('matched',new)
