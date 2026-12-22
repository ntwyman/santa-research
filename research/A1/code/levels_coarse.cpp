// A1 instrumented copy of santai@7faa387 solvers/experiments/math/r7/levels.cpp (Nick Twyman, santai).
// Transitions unchanged. Added: args STOP PERIOD (scan stops after index STOP; prints every PERIOD
// indices "i minPartial trims fictPools wasteGap states"), trim/pool counters. With STOP=0 the final
// line equals the original program's output.
// PARETO variant (env R7_PARETO set): trim pools and the e>=H aggregate keep, per credit, the Pareto
// frontier of (cost, waste) instead of independent minima. Sound: every discarded/aggregate witness
// (c,w) is dominated by a frontier point (c'<=c, w'<=w) whose pooled slot is >= its residual sum.
// DOM variant (env R7_DOM=M): at a trim, a discarded state B is dropped without pooling if some KEPT
// state A at the same level and credit dominates it: cost_A<cut<=cost_B and B's slots pack into A's
// slots (first-fit-decreasing certificate). Pooled cost = min cost over undominated discarded states
// (at most M are tested per credit in cost order; if all M are dominated the (M+1)th cost is used);
// pooled waste = min waste over ALL discarded (conservative). Sound: dropped witnesses follow A.
// COARSE variant (env R7_COARSE=k, R7_K2=K2): at a trim each discarded state is first replaced by its
// own coarsening (k largest slots kept, all other slots merged into one) - a per-state merge, sound by the
// ten-slot-merge argument; equal coarse keys keep min cost (waste equal by the slack equation). The K2
// cheapest coarse states (cost strictly below the K2-th) are kept; only the rest are pooled per credit.
// Without R7_PARETO the frontier is collapsed to (min cost, min waste) = original behaviour.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdlib>
#include <cstdint>
#include <iostream>
#include <vector>
using namespace std;
using Key=__uint128_t;
constexpr int INF=1000000000;
constexpr Key MASK=(Key(1)<<70)-1;
int threshold,charge; bool pareto=false; int coarseK=0,K2=0; int domM=0; long long nDomTest=0,nDomHit=0,nPoolSkipped=0; long long nTrims=0,nFict=0,wasteGap=0;
struct State {Key packed; int cost, waste;};
typedef vector<pair<int,int>> FV;
static int unpack(Key k,int* s){int m=0;for(int a=0;a<70;a+=7){int v=(k>>a)&127;if(!v)break;s[m++]=v;}return m;} // descending
static bool packs(const int* b,int nb,const int* a,int na){ // FFD: b items (desc) into a bins
    int res[10];for(int q=0;q<na;q++)res[q]=a[q];
    for(int q=0;q<nb;q++){int z=0;while(z<na&&res[z]<b[q])z++; if(z==na)return false; res[z]-=b[q];}
    return true;
}
static void frontier(FV& v){ // (cost,waste) -> Pareto-minimal set, or collapse to independent minima
    if(v.empty())return;
    if(!pareto){int a=INF,b=INF;for(auto p:v){a=min(a,p.first);b=min(b,p.second);}v.assign(1,{a,b});return;}
    sort(v.begin(),v.end()); FV o; int bw=INF;
    for(auto p:v) if(p.second<bw){o.push_back(p);bw=p.second;}
    v.swap(o);
}
struct Layer{
 vector<int> slots,used;
 vector<State> states;
 explicit Layer(int width):slots(64,-1){
    while(int(slots.size())<64*(width+8))slots.resize(slots.size()*2,-1);
 }
 void clear(){
    for(int h:used) slots[h]=-1;
    used.clear();states.clear();
 }
 void put(Key k,int cost,int w=0){
    auto hash=k*0x9e3779b97f4a7c15ULL;
    int h=(hash^(hash>>32))&(slots.size()-1);
    while(slots[h]!=-1){
        auto &a=states[slots[h]];
        if(a.packed==k){a.cost=min(a.cost,cost);a.waste=min(a.waste,w);return;}
        h=(h+1)&(slots.size()-1);
    }
    slots[h]=states.size();used.push_back(h);states.push_back({k,cost,w});
 }
 void trim(int k,int slack){
    if(int(states.size())<=k)return;
    if(getenv("R7_POOL")) cerr<<"P";
    nth_element(states.begin(),states.begin()+k-1,states.end(),[](State a,State b){return a.cost<b.cost;});
    int cut=states[k-1].cost;
    int least[5]={INF,INF,INF,INF,INF};
    int cheapest[5]={INF,INF,INF,INF,INF},j=0,cw[5]={INF,INF,INF,INF,INF};
    nTrims++;
    stable_partition(states.begin(),states.end(),[&](const State& s){return s.cost<cut;});
    for(auto st:states){
       if(st.cost<cut){j++;continue;}
       int r=st.packed>>70;
       if(st.cost<cheapest[r]||(st.cost==cheapest[r]&&st.waste<cw[r]))cw[r]=st.waste;
       cheapest[r]=min(cheapest[r],st.cost);least[r]=min(least[r],st.waste);
    }
    for(int r=0;r<5;r++)if(cheapest[r]<INF&&cw[r]>least[r]){nFict++;wasteGap+=cw[r]-least[r];}
    FV fr[5]; vector<State> extra; // kept coarse states, appended after the final resize
    if(coarseK>0 && size_t(j)<states.size()){
       vector<State> cs;
       for(size_t q=j;q<states.size();q++){
          int s[10];int m=unpack(states[q].packed&MASK,s);
          if(m>coarseK+1){int rest=0;for(int z=coarseK;z<m;z++)rest+=s[z];s[coarseK]=rest;m=coarseK+1;sort(s,s+m,greater<int>());}
          Key nk=0;for(int z=0;z<m;z++)nk|=Key(s[z])<<(7*z);
          cs.push_back({(states[q].packed&~MASK)|nk,states[q].cost,states[q].waste});
       }
       sort(cs.begin(),cs.end(),[](const State&a,const State&b){return a.packed<b.packed||(a.packed==b.packed&&a.cost<b.cost);});
       size_t o=0;for(size_t q=0;q<cs.size();q++){if(o&&cs[o-1].packed==cs[q].packed){assert(cs[o-1].waste==cs[q].waste);continue;}cs[o++]=cs[q];}
       cs.resize(o);
       states.resize(j);
       if(int(cs.size())>K2){
          nth_element(cs.begin(),cs.begin()+K2-1,cs.end(),[](State a,State b){return a.cost<b.cost;});
          int cut2=cs[K2-1].cost;
          for(auto& st:cs){if(st.cost<cut2)extra.push_back(st);else fr[int(st.packed>>70)].push_back({st.cost,st.waste});}
       } else {for(auto& st:cs)extra.push_back(st);}
    } else
    if(domM){
       // kept states by credit, with unpacked slots
       vector<array<int,11>> kept[5];
       for(int q=0;q<j;q++){array<int,11> s{};s[10]=unpack(states[q].packed&MASK,s.data());kept[int(states[q].packed>>70)].push_back(s);}
       vector<int> idx[5];
       for(size_t q=j;q<states.size();q++)idx[int(states[q].packed>>70)].push_back(q);
       for(int r=0;r<5;r++){
          if(idx[r].empty())continue;
          int wmin=INF;for(int q:idx[r])wmin=min(wmin,states[q].waste);
          sort(idx[r].begin(),idx[r].end(),[&](int x,int y){return states[x].cost<states[y].cost;});
          int pc=-1,tested=0;
          for(int q:idx[r]){
             if(tested==domM){pc=states[q].cost;break;}
             tested++;
             int b[10];int nb=unpack(states[q].packed&MASK,b),sb=0,mb=nb?b[0]:0;for(int z=0;z<nb;z++)sb+=b[z];
             bool dom=false;
             for(auto& s:kept[r]){int na=s[10];if(!na||s[0]<mb)continue;int sa=0;for(int z=0;z<na;z++)sa+=s[z];if(sa<sb)continue;
                nDomTest++; if(packs(b,nb,s.data(),na)){dom=true;break;}}
             if(dom){nDomHit++;continue;}
             pc=states[q].cost;break;
          }
          if(pc<0){nPoolSkipped++;continue;} // every discarded state of this credit is dominated
          fr[r].push_back({pc,wmin});
       }
    } else
    for(size_t q=j;q<states.size();q++)fr[int(states[q].packed>>70)].push_back({states[q].cost,states[q].waste});
    states.resize(j);
    for(auto& st:extra)states.push_back(st);
    for(int r=0;r<=4;r++){frontier(fr[r]);for(auto p:fr[r]){
        int waste=p.second; assert(slack>=2*r+waste);
        states.push_back({(Key(r)<<70)+Key((slack-2*r-waste)/5),p.first,waste});
    }}
 }
};
Key add(Key key,int x){
    if(!x)return key;
    if(key>>63){
        int last=key>>63,second=(key>>56)&127;
        key&=(Key(1)<<63)-1;
        if(x<=second)x+=last;
        else key=add(key&((Key(1)<<56)-1),last+second);
    }
    int sh=0;
    while(((key>>sh)&127)>Key(x))sh+=7;
    Key mask=(Key(1)<<sh)-1;
    return (key&mask)+(Key(x)<<sh)+((key&~mask)<<7);
}
int main(int argc,char **argv){
 int n,k;
 if(argc!=6||!(cin>>n)||n<1||n>300000)return 1;
 int stop=atoi(argv[4]),period=atoi(argv[5]); if(stop<0||stop>=n||period<1)return 1;
 threshold=atoi(argv[2]); charge=atoi(argv[3]); if(threshold<3||threshold>5||charge<3||charge>threshold)return 1; k=atoi(argv[1]); if(k<1||k>100000)return 1;
 vector<int> c(n);
 for(auto& x:c)if(!(cin>>x)||x<=0||x>100||(x!=2 && x%5))return 1;
 vector<Layer> cur(threshold,Layer(k)),next(threshold,Layer(k));
 int slack=0;
 pareto=getenv("R7_PARETO")!=nullptr; if(getenv("R7_DOM"))domM=atoi(getenv("R7_DOM")); if(getenv("R7_COARSE")){coarseK=atoi(getenv("R7_COARSE"));K2=atoi(getenv("R7_K2"));assert(coarseK>=0&&coarseK<=8&&K2>=1);}
 array<FV,5> far;
 cur[0].put(0,0);
 long long base=0;
 for(int i=n-1;i>=stop;i--){
    int rise=c[i]>slack,u=i?1:4;
    slack+=100*rise-c[i];
    if(rise)base+=i+4;
    for(auto& v:next)v.clear();
    array<FV,5> f;
    auto pushFar=[&](int r,int v,int w){ f[r].push_back({v+charge*u,w}); };
    for(int r=0;r<5;r++)for(auto pt:far[r]){
        auto advance=[&](int credit,int increment){
            int w=pt.second+increment;
            pushFar(credit,pt.first,w);
            if(rise && slack+100*(threshold-1)>=2*credit+w)
                next[threshold-1].put((Key(credit)<<70)+Key((slack+100*(threshold-1)-2*credit-w)/5),pt.first+(threshold-1)*u,w);
        };
        if(c[i]!=2)advance(r,0);
        else if(r)advance(r-1,0);
        else{advance(1,1);advance(4,0);}
    }
    for(int e=0;e<threshold;e++)for(auto state:cur[e].states){
        Key p=state.packed; int v=state.cost;
        int t=e-rise;
        int credit=p>>70;
        Key key=p&MASK;
        if(c[i]==2 && credit){
            assert(t>=0);
            next[t].put((Key(credit-1)<<70)+key,v+t*u,state.waste);
            continue;
        }
        auto place=[&](int x,int remaining){
            int w=state.waste+(c[i]==2 && x==1);
            Key tag=Key(remaining)<<70;
            if(t>=0){
                int j=0;
                while(j<70 && ((key>>j)&127)>Key(x))j+=7;
                if(j<70 && ((key>>j)&127)==Key(x)){
                    Key mask=(Key(1)<<j)-1;
                    next[t].put(tag+(key&mask)+((key>>7)&~mask),v+t*u,w);
                    return;
                }
                for(int a=0,last=-1;a<j;a+=7){
                    int r=(key>>a)&127;
                    if(r==last)continue;
                    last=r;
                    Key m=(Key(1)<<a)-1;
                    next[t].put(tag+add((key&m)+((key>>7)&~m),r-x),v+t*u,w);
                }
            }
            if(t+1==threshold)pushFar(remaining,v,w);
            else next[t+1].put(tag+add(key,20-x),v+(t+1)*u,w);
        };
        if(c[i]==2){place(1,1);place(2,4);}
        else place(c[i]/5,credit);
    }
    for(auto& v:f)frontier(v);
    far=f;
    for(int e=0;e<threshold;e++)next[e].trim(k,slack+100*e);
    cur.swap(next);
    if(i%period==0||i==stop){
       int m=INF; size_t ns=0; for(auto& f:far)for(auto p:f)m=min(m,p.first);
       for(auto& a:cur){ns+=a.states.size();for(auto st:a.states)m=min(m,st.cost);}
       cout<<"P "<<i<<' '<<m<<' '<<nTrims<<' '<<nFict<<' '<<wasteGap<<' '<<ns<<' '<<nDomHit<<' '<<nPoolSkipped<<'\n';
    }
 }
 int ans=INF; for(auto& f:far)for(auto p:f)ans=min(ans,p.first);
 for(auto& a:cur)for(auto st:a.states)ans=min(ans,st.cost);
 cout<<base+ans<<'\n';
}
