"""Audit the recorded sweep or compare a fresh replay apart from timing."""
import csv
from pathlib import Path
import sys

from rank import inputs, profile, ranking, V14

ROOT = Path("experiments/E-A2c")


def rows(folder, name):
    with (folder/(name+".csv")).open() as stream:
        return list(csv.DictReader(stream))


def stable(records):
    return [{k:v for k,v in r.items() if k not in ("cpu_s","wall_s")} for r in records]


def main(folder):
    if folder != ROOT:
        for name in ("ranking","control","sweep"):
            assert stable(rows(folder,name)) == stable(rows(ROOT,name)), name
    scores = rows(folder,"ranking")
    assert len(scores)==300
    for plan,prefix in [(inputs(),""),(inputs(V14),"v14_")]:
        ranks = ranking(profile(*plan))
        for r in scores:
            assert ranks[int(r["block"])] == tuple(int(r[prefix+k]) for k in
                                                   ("rank","peak100","total","peak_at"))
    _, plan = inputs()
    tab = rows(folder,"sweep")
    assert len(tab)==322
    for r in tab:
        assert int(r["gain"])==0 and r["old"]==r["new"] and r["status"] in ("tie","fallback")
        assert not r["patch_sha256"] and r["selected"]=="0"
        assert float(r["cpu_s"])>0 and float(r["wall_s"])>0
        lo, hi = int(r["lo"]),int(r["hi"])
        assert sum(max(g)+4 for g in plan[lo:hi])==int(r["old"])
        assert sum(map(len,plan[lo:hi]))==int(r["items"])
        assert hi-lo==int(r["groups"])
    primary = sorted((r for r in tab if r["run"] in {"odd","even"}),key=lambda r:int(r["a"]))
    assert len(primary)==300 and sorted(int(r["rank"]) for r in primary)==list(range(1,301))
    end = 0
    for j,r in enumerate(primary):
        a,b = 1000*j, 1000*(j+1)
        assert (a,b,end)==tuple(int(r[k]) for k in ("a","b","lo"))
        assert (int(r["D"]), int(r["E"])) == ((12,4) if j else (9,2))
        assert all(a<=max(g)<b for g in plan[end:int(r["hi"])])
        end = int(r["hi"])
    assert end==len(plan)==68247
    assert sum(int(r["items"]) for r in primary)==300000
    assert sum(int(r["old"]) for r in primary)==10245623436
    wide = [r for r in tab if r["run"]=="wide"]
    assert {r["block"] for r in primary if r["status"]=="fallback"} == {r["block"] for r in wide}
    for r in wide:
        assert (r["D"],r["E"],r["status"])==("15","4","tie")
        p=primary[int(r["block"])//1000]
        assert all(r[k]==p[k] for k in ("a","b","lo","hi","old","new"))
    def outcomes(name):
        keys = ("rank","a","b","lo","hi","D","E","old","new","status")
        return [tuple(r[k] for k in keys) for r in tab if r["run"]==name]
    assert len(outcomes("pilot"))==10 and outcomes("pilot")==outcomes("paired")
    control = rows(folder,"control")
    assert [(r["engine"],int(r["a"]),int(r["gain"])) for r in control] == [
        (engine,a,gain) for engine in ("tight","a2b") for a,gain in ((111000,0),(111700,16))]
    print("Verified 300 disjoint blocks, 22 further searches and 4 v14 controls")


if __name__=="__main__":
    main(Path(sys.argv[1]) if len(sys.argv)>1 else ROOT)
