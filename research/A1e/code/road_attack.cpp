// A1e ATTACK COPY of research/A2e/road.cpp @1598dfc. Changes (all within the claim's stated scope):
//  * pressure ceiling constants 18 (CBASE), 5 (CDIV), 80 (CMAX) and the J growth period 8 (GPER) are macros
//    (the proof allows any predetermined ceilings rising by <= 1 per scan step; the code still asserts that);
//  * counters (clean seeds, paid seeds put) and extra output fields in the batch mode:
//    "min width excess merges cuts seedsClean seedsPaid origin second".
// Forward dynamic program, scanning actual positions from high to low.
#include "slots.h"
#include <ctime>
#include <fstream>
#include <string>
#include <cstdlib>

#ifdef REENTRY
#ifdef STRESS
constexpr int D=2, E=14, largest=8191;
#else
constexpr int D=23, E=14, largest=8191;
#endif
#else
constexpr int D=25, E=14, largest=19;
#endif
constexpr int N=5*(E+1);
using H=array<Cost,E+2>;
#ifdef SPLIT
#if !defined(REENTRY) || !defined(PRESSURE) || defined(PAIRS) || defined(FULL)
#error split requires an unrestricted pressure run
#endif
#ifndef GPER
#define GPER 8
#endif
constexpr int growth(int i) { return GPER>0 && i%GPER==0; }
#endif
uint64_t seedsClean=0, seedsPaid=0;
struct Stats {
    uint64_t rows=0, maxrows=0, width=0, excess=0, merges=0;
    int peakAt=-1;
};
struct Input {
    int n, band, first=4;
    vector<int> c, rise, ub, slack;
    vector<H> after;
#ifdef SPLIT
    vector<H> extra;
#endif
#ifdef PRESSURE
    vector<int> bound;
#endif
    void read() {
        cin>>n>>band;
        if (getenv("OFFSET")) first+=stoi(getenv("OFFSET"));
        assert(4<=first && first<=300004);
        assert(cin && 1<=n && n<=300000 && 0<=band && band<=1000000);
        c.resize(n); rise.resize(n); ub.resize(n); slack.resize(n);
        for (auto &x:c) {
            cin>>x;
            assert(x==2 || (x>0 && x<=100 && x%5==0));
        }
        for (auto &u:ub) {cin>>u; assert(u==0 || u==1);}
        assert(cin);
        int s=0, e=0;
        for (int i=n-1; i>=0; --i) {
            rise[i]=c[i]>s;
            s+=100*rise[i]-c[i];
            slack[i]=s;
            e+=ub[i]-rise[i];
            assert(e>=0);
            ub[i]=e;
        }
        // Lower bound on the peak of future relative charges: opening
        // only when required by volume. A terminal margin of band sets
        // a separate final price limit of zero relative to the UB.
#ifdef PRESSURE
        bound.assign(n+1,0);
        int pressure=0;
        for (int i=0;i<n;++i) {
            pressure=max(0,pressure+4*ub[i]-1);
#ifndef CBASE
#define CBASE 18
#endif
#ifndef CDIV
#define CDIV 5
#endif
#ifndef CMAX
#define CMAX 80
#endif
            bound[i+1]=max(band,min(CMAX,CBASE+pressure/CDIV));
            assert(bound[i]<=bound[i+1]+1);
        }
#endif
        after.resize(n);
        after[0].fill(band);
#ifdef SPLIT
        extra.resize(n);
        extra[0].fill(0);
#endif
#ifdef FULL
        assert(slack[0]==0 && ub[0]==0);
        for (int j=1;j<=E+1;++j) after[0][j]=INF/2;
#endif
        for (int i=1; i<n; ++i)
            for (int j=0; j<=E+1; ++j) {
                int t=max(0,j-rise[i-1]);
                Cost now=0;
#ifdef PRESSURE
                now=band-bound[i];
#endif
                after[i][j]=max(now,after[i-1][t]+Cost(t-ub[i-1])*(i==1?first:1));
#ifdef SPLIT
                // Once w>0, zero volume slack forces positive excess.
                t=max(t,int(slack[i-1]==0));
                extra[i][j]=max(Cost(0),extra[i-1][t]+Cost(t-ub[i-1])*(i==1?first:1)-growth(i-1));
#endif
            }
    }
};

struct DP {
    const Input &q;
    vector<Layer> cur, next;
    Stats st;
    int i;
    Cost ceiling;
    size_t keep=0;
    int guard=0;
    bool priced=false;
    uint64_t cuts=0;
    vector<Cost> prices;
#ifdef SPLIT
    Cost second;
    size_t limit;
    // The slack identity recovers the waste class from the key.
    bool paid(int z, Key key) const {
        int w=100*(z/5)+q.slack[i]-2*(z%5);
        if (w%5) return true;
        for (int j=0;slot(key,j);++j) w-=5*slot(key,j);
        assert(w>=0);
        return w>0;
    }
    void trim_paid() {
        second=min(second+growth(i),Cost(q.bound[i]));
        prices.clear();
        for (int z=0;z<N;++z) for (const auto &r:cur[z].rows) {
            Cost score=r.cost+q.extra[i][z/5];
            if (score<=second && paid(z,r.key)) prices.push_back(score);
        }
        size_t cap=limit;
#ifdef TAIL
        if (i<16000) cap=max(cap,size_t(200000));
        if (i<1173) cap=max(cap,size_t(1000000));
#endif
        if (prices.size()>cap) {
            nth_element(prices.begin(),prices.begin()+cap,prices.end());
            second=prices[cap]-1;
            ++cuts;
        }
        for (int z=0;z<N;++z) {
            auto &l=cur[z];
            if (l.rows.empty()) continue;
            auto &dest=next[z];
            dest.clear();
            for (const auto &r:l.rows)
                if (r.cost+q.extra[i][z/5]<=second || !paid(z,r.key))
                    dest.put(r.key,r.cost,r.level,r.parent);
            swap(l,dest);
        }
    }
#endif
    explicit DP(const Input &a):q(a),cur(N),next(N),i(q.n-1),ceiling(q.band) {
        cur[0].put(0,0,0,0);
#ifdef SPLIT
        assert(getenv("LIMIT") && !getenv("KEEP"));
        limit=stoul(getenv("LIMIT"));
        second=q.bound[q.n];
#endif
#ifdef REENTRY
        if (getenv("KEEP")) {
            keep=stoul(getenv("KEEP"));
            assert(keep>0 && q.band==0);
            priced=getenv("PRICED")!=nullptr;
            if (getenv("GUARD")) guard=stoi(getenv("GUARD"));
            assert(0<=guard && guard<=10000);
        }
#endif
    }

    void step() {
        const int w=i?1:q.first;
        for (auto &l:next) l.clear();
        for (int z=0; z<N; ++z) for (const State &r:cur[z].rows) {
            int t=z/5-q.rise[i], credit=z%5;
            Key k=r.key;
            Cost val=r.cost+Cost(t-q.ub[i])*w;
            bool fit=t>=0 && val+q.after[i][t]<=ceiling;
            if (!fit && t>=0) continue; // bound monotone in excess
            if (q.c[i]==2 && credit) {
                assert(t>=0);
                next[t*5+credit-1].put(k,val,t,r.parent);
                continue;
            }
            if (dominated(cur[z],r)) continue;
            bool open=val+w+q.after[i][t+1]<=ceiling;
            auto place=[&](int x,int after){
                if (fit) {
                    auto &dest=next[5*t+after];
                    int j=0;
                    while (slot(k,j) && slot(k,j)<x) ++j;
                    if (slot(k,j)==x) {
                        dest.put(erase_at(k,j),val,t,r.parent);
                        return;
                    }
                    for (int last=0; slot(k,j); ++j) {
                        int y=slot(k,j);
                        if (y==last) continue;
                        last=y;
                        dest.put(insert_room(erase_at(k,j),y-x),val,t,r.parent);
                    }
                }
                if (!open) return;
                if (t+1>E) { ++st.excess; return; }
                Key opened=k;
                if (x!=20 && slot(k,D-1)) {
#if defined(REENTRY) && (defined(PRESSURE) || defined(MERGE))
                    // Relaxation only. Merge the two smallest old rooms.
                    ++st.merges;
                    int joined=slot(k,0)+slot(k,1);
#ifndef STRESS
                    assert(joined<31);
#endif
                    opened=insert_room(erase_at(erase_at(k,0),0),joined);
#else
                    ++st.width; return;
#endif
                }
                next[5*(t+1)+after].put(insert_room(opened,20-x),val+w,t+1,r.parent);
            };
            if (q.c[i]==2) {
#ifdef PAIRS
                static_assert(PAIRS>=0 && PAIRS<5);
                const int prior=(i+1==q.n ? 0 : q.slack[i+1])%5;
                if (i+q.first-4<1173 || prior<PAIRS) place(1,1);
#elif !defined(FULL)
                place(1,1);
#endif
                place(2,4);
            }
            else place(q.c[i]/5,credit);
        }
#ifdef REENTRY
        // Cover the final transition from relative cost > band to <= band.
        // All earlier history is forgotten. e is the AFTER-step excess.
        int stop=q.ub[i];
        Cost priorLimit=ceiling;
#ifdef PRESSURE
        assert(!keep);
        priorLimit=q.bound[i+1];
#ifdef SPLIT
        if (growth(i) || q.bound[i]>priorLimit) ++stop;
#else
        if (q.bound[i]>priorLimit) ++stop;
#endif
#endif
        assert(stop<=E+1);
        for (int e=0; e<stop; ++e) {
            Cost v=priorLimit+1+Cost(e-q.ub[i])*w;
#ifdef SPLIT
            Cost paidPrice=second+1+Cost(e-q.ub[i])*w;
            if (paidPrice+q.after[i][e]>ceiling) continue;
            for (int cr=0; cr<=4; ++cr) {
                int total=100*e+q.slack[i]-2*cr;
                if (total<0) continue;
                auto &dest=next[5*e+cr];
                if (!(total%5) && v+q.after[i][e]<=ceiling)
                    {dest.put(insert_room(0,total/5),v,e,i+1); ++seedsClean;}
                if (total>0) {dest.put(insert_room(0,(total-1)/5),paidPrice,e,i+1); ++seedsPaid;}
            }
#else
            if (v+q.after[i][e]>ceiling) continue;
            for (int cr=0; cr<=4; ++cr) {
                int total=100*e+q.slack[i]-2*cr;
                if (total<0) continue;
#ifdef PAIRS
                // At an early return keep only possible residues of pair waste.
                // Physical early waste is at most PAIRS < 5, hence exact here.
                if (i+q.first-4>=1173 && total%5>PAIRS) continue;
#endif
#ifdef FULL
                if (total%5) continue; // no pair waste, credit fixed modulo 5
#endif
                next[5*e+cr].put(insert_room(0,total/5),v,e,i+1);
            }
#endif
        }
#endif
        cur.swap(next);
#ifdef SPLIT
        trim_paid();
#endif
#ifdef REENTRY
        if (keep) {
            size_t total=0;
            for (const auto &l:cur) total+=l.rows.size();
            if (total>keep) {
                prices.clear();
                for (int z=0;z<N;++z) for (auto &r:cur[z].rows)
                    if (!priced || !dominated(cur[z],r))
                        prices.push_back(r.cost+q.after[i][z/5]);
            }
            if (total>keep && prices.size()>keep) {
                nth_element(prices.begin(),prices.begin()+keep,prices.end());
                assert(prices[keep]<=ceiling);
                Cost inner=prices[keep]-1;
                ceiling=min(ceiling,inner+guard);
                ++cuts;
                // This layer will only be queried by dominated(), next is
                // cleared before insertion. Rebuild to avoid stale keys.
                for (int z=0;z<N;++z) {
                    auto &l=cur[z];
                    if (l.rows.empty()) continue;
                    Layer &dest=next[z];
                    dest.clear();
                    Cost pooled=INF;
                    int room=0;
                    for (auto &r:l.rows) {
                        Cost score=r.cost+q.after[i][z/5];
                        if (score<=inner) dest.put(r.key,r.cost,r.level,r.parent);
                        else if (score<=ceiling) {
                            pooled=min(pooled,r.cost);
                            int sum=0;
                            for (int j=0; slot(r.key,j); ++j) sum+=slot(r.key,j);
                            room=max(room,sum);
                        }
                    }
                    if (pooled<INF) dest.put(insert_room(0,room),pooled,z/5,q.n+1);
                    swap(l,dest);
                }
            }
        }
#endif
        size_t count=0;
        for (auto &l:cur) count+=l.rows.size();
        st.rows+=count;
        if (count>st.maxrows) {st.maxrows=count; st.peakAt=i;}
        --i;
    }
    Cost minimum() const {
        Cost best=keep?ceiling+1:INF;
#ifdef SPLIT
        best=second+1;
#endif
        for (const auto &l:cur) for (const auto &r:l.rows) best=min(best,r.cost);
        return best;
    }
    int origin() const {
        Cost best=minimum();
        for (const auto &l:cur) for (const auto &r:l.rows)
            if (r.cost==best) return int(r.parent)-1;
        return -1;
    }
    void check() const {
        for (int z=0;z<N;++z) for (const auto &r:cur[z].rows) {
            int sum=0;
            for (int j=0;slot(r.key,j);++j) {
                assert(j<D && slot(r.key,j)<=largest && (!j || slot(r.key,j)>=slot(r.key,j-1)));
                sum+=slot(r.key,j);
            }
            int waste=(i+1==q.n?0:q.slack[i+1])+100*(z/5)-5*sum-2*(z%5);
            assert(waste>=0 && r.level==z/5);
        }
    }
    void save(const string &path) const {
        ofstream f(path+".tmp",ios::binary);
        f<<q.n<<" "<<q.band<<" "<<i<<"\n";
        if (keep) f<<keep<<" "<<ceiling<<" "<<cuts<<"\n";
#ifdef SPLIT
        f<<limit<<" "<<second<<" "<<cuts<<"\n";
#endif
        for (auto &l:cur) {
            uint32_t n=l.rows.size();
            f.write((const char*)&n,sizeof(n));
            f.write((const char*)l.rows.data(),n*sizeof(State));
        }
        f.close(); assert(f);
        assert(rename((path+".tmp").c_str(),path.c_str())==0);
    }
    void load(const string &path) {
        ifstream f(path,ios::binary);
        if (!f) return;
        int n,band;
        f>>n>>band>>i;
        assert(n==q.n && band==q.band && f.get()=='\n');
#ifdef SPLIT
        size_t cap; f>>cap>>second>>cuts;
        assert(cap==limit && second<=q.bound[i+1] && f.get()=='\n');
#endif
        if (keep) {
            size_t k; f>>k>>ceiling>>cuts;
            assert(k==keep && f.get()=='\n');
        }
        for (auto &l:cur) {
            l.clear();
            uint32_t n=0;
            f.read((char*)&n,sizeof(n));
            for (uint32_t j=0;j<n;++j) {
                State r;
                f.read((char*)&r,sizeof(r));
                l.put(r.key,r.cost,r.level,r.parent);
            }
        }
        assert(f && f.peek()==EOF);
        check();
    }
};

int main(int argc,char **argv) {
    ios::sync_with_stdio(false); cin.tie(nullptr);
    if (argc==1) {
        int m; cin>>m;
        while(m--) {
            Input q; q.read(); DP d(q);
            while (d.i>=0) { d.step(); d.check(); }
            cout<<d.minimum()<<" "<<d.st.width<<" "<<d.st.excess;
#ifdef STRESS
            cout<<" "<<d.st.merges;
#endif
#ifdef SPLIT
            cout<<" ATT "<<d.st.merges<<" "<<d.cuts<<" "<<seedsClean<<" "<<seedsPaid<<" "<<d.origin()<<" "<<d.second;
#endif
            seedsClean=seedsPaid=0;
            cout<<"\n";
        }
        return 0;
    }
    assert(argc==4);
    Input q; q.read(); DP d(q);
    string path=argv[1];
    int stop=stoi(argv[2]);
    double budget=stod(argv[3]);
    d.load(path);
    while (d.i>=stop) {
        d.st=Stats{};
        int high=d.i+1;
        double start=double(clock())/CLOCKS_PER_SEC;
        while (d.i>=stop && d.i>=high-1000) {
            d.step();
            if (double(clock())/CLOCKS_PER_SEC>=budget || d.st.maxrows>5000000) break;
        }
        d.check();
        d.save(path);
        cout<<high<<" "<<d.i+1<<" "<<d.minimum()<<" "<<d.st.rows<<" "<<d.st.maxrows
            <<" "<<d.st.peakAt<<" "<<d.st.width<<" "<<d.st.excess<<" "
            <<double(clock())/CLOCKS_PER_SEC-start
#ifdef REENTRY
            <<" "<<d.origin()
#endif
            ;
#if defined(PRESSURE) || defined(MERGE)
        cout<<" "<<d.st.merges;
#endif
        if (d.keep) cout<<" "<<d.ceiling<<" "<<d.cuts;
#ifdef SPLIT
        cout<<" "<<d.second<<" "<<d.cuts;
#endif
        cout<<endl;
        assert(d.minimum()!=INF);
        if (double(clock())/CLOCKS_PER_SEC>=budget || d.st.maxrows>5000000) break;
    }
}
