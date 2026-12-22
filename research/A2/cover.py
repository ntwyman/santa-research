"""Add observation-only diagnostics to scratch copies of the pinned santai sources."""

from pathlib import Path
import sys

# Observe split minima over exactly the candidates offered to a bucket.
# The second field of the lexicographic minimum is the least waste AT minimum cost.
HEADER = """
struct Probe {
    int size=0;
    int waste=1000000000;
    std::pair<int,int> best={1000000000,1000000000};
    void see(int c,int w) {
        ++size;
        best=std::min(best,std::make_pair(c,w));
        waste=std::min(waste,w);
    }
    bool split() const {return waste<best.second;}
};
bool collision, mergeSlots, exitFar, exitZero, bucket, splitTrim, splitFar;
"""
FOOTER = """
 if(collision) cerr<<"D";
 if(mergeSlots) cerr<<"M";
 if(exitFar) cerr<<"E";
 if(exitZero) cerr<<"Z";
 if(bucket) cerr<<"B";
 if(splitTrim) cerr<<"T";
 if(splitFar) cerr<<"F";
"""
TRIM = """
    for(auto &q:discarded){
        bucket |= q.size>1;
        splitTrim |= q.split();
    }
"""
FAR = "for(auto &q:aggregate) splitFar |= q.split();"
EXIT = "exitFar=true; exitZero |= i==0;"

# audit stores live room in units of five, so minimizing -room at fixed
# level, credit and suffix is equivalent to minimizing waste.
LEVELS = [
    ('a.cost=min(a.cost,cost);', 'collision |= a.cost!=cost;'),
    ('int cut=states[k-1].cost;', 'Probe discarded[5];'),
    ('int r=st.packed>>70;', 'discarded[r].see(st.cost,st.waste);'),
    ('states.resize(j);', TRIM),
    ('if(key>>63){', 'mergeSlots=true;'),
    ('array<Far,5> f{};', 'Probe aggregate[5];'),
    ('f[r].cost=min(f[r].cost,v+charge*u);', 'aggregate[r].see(v+charge*u,w);'),
    ('next[threshold-1].put(', EXIT),
    ('far=f;', FAR),
]
AUDIT = [
    ('item.value=min(item.value,cost);', 'collision |= item.value!=cost;'),
    ('vector<int> scores;', 'cerr<<"P"; Probe discarded[5];'),
    ('room[r.prepaid]=max(room[r.prepaid],sum);', 'discarded[r.prepaid].see(r.value,-sum);'),
    ('rows.erase(split,rows.end());', TRIM),
    ('if(a[9] && x>a[8]){', 'mergeSlots |= a[9]!=0;'),
    ('Costs next,lower;', 'Probe aggregate[5];'),
    ('next[credit]=min(next[credit],cost+charge*unit);', 'aggregate[credit].see(cost+charge*unit,lost);'),
    ('if(remaining%5)abort();', EXIT),
    ('distant=next;debt=lower;', FAR),
]


def instrument(name, source):
    def change(key, replacement):
        nonlocal source
        if source.count(key) != 1:
            raise ValueError(f"unexpected {name} source at {key}")
        source = source.replace(key, replacement)

    change("using namespace std;", "#include <utility>\nusing namespace std;\n" + HEADER)
    for key, before in (LEVELS if name == "levels" else AUDIT):
        if key in ("if(key>>63){", "int r=st.packed>>70;", "Costs next,lower;",
                   "array<Far,5> f{};", "int cut=states[k-1].cost;"):
            change(key, key + before)
        elif key == "next[threshold-1].put(":
            # The single-statement if in levels has no braces.
            change(key, "{" + before + key)
            change("far[r].cost+(threshold-1)*u,w);", "far[r].cost+(threshold-1)*u,w);}")
        else:
            change(key, before + key)
    change("cout<<", FOOTER + "cout<<")
    return source


if __name__ == "__main__":
    for engine in ("levels", "audit"):
        src = (Path(sys.argv[1]) / f"{engine}.cpp").read_text()
        Path(f"/tmp/{engine}-trace.cpp").write_text(instrument(engine, src))
