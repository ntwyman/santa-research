// A1c SELECTION variant (env R7_SEL): changes ONLY which states trim keeps; pooling of the discarded
// states (per credit: min cost, min waste, one slot) is unchanged, so validity holds for every rule (G1 1.3(c)).
//   0 = original (keep cost < cut, cut = K-th smallest cost)
//   1 = fill: keep exactly K-1 states, ranked by (cost, #slots asc, largest slot desc)
//   2 = credit: per credit class r keep floor((K-1)*N_r/N) (>=1 if N_r>0, total <= K-1) by rule-1 order
//   3 = look: keep K-1 ranked by (cost + one-step lookahead charge, cost, #slots)
//   4 = coarse: keep K-1 ranked by (cost + LAMBDA*#slots), LAMBDA = env R7_LAMBDA (default 1)
//   5 = look2: keep K-1 ranked by (cost + exact two-step lookahead charge over all placements, cost, #slots)
// Args: K H C [STOP PERIOD]  (3 args = oracle protocol, prints only the bound).
// A1 instrumented copy of santai@7faa387 solvers/experiments/math/r7/levels.cpp (Nick Twyman, santai).
// Transitions unchanged. Added: args STOP PERIOD (scan stops after index STOP; prints every PERIOD
// indices "i minPartial trims fictPools wasteGap states"), trim/pool counters. With STOP=0 the final
// line equals the original program's output.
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
int threshold,charge; int sel=0,lambda=1; int gNextC=-1,gNextRise=0,gNextU=1,gNext2C=-1,gNext2Rise=0,gNext2U=1; long long nKept=0,nCut=0; long long nTrims=0,nFict=0,wasteGap=0;
struct State {Key packed; int cost, waste;};
Key add(Key key,int x);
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
 static int nslots(Key k){int m=0;for(int a=0;a<70;a+=7)if((k>>a)&127)m++;return m;}
 int look(const State& st,int e) const { // min charge at the next index (exact for one step)
    if(gNextC<0)return 0;
    int t=e-gNextRise,cr=int(st.packed>>70),mx=int(st.packed&127);
    if(gNextC==2&&cr)return t*gNextU;
    int x=gNextC==2?1:gNextC/5;
    return (t>=0&&mx>=x?t:t+1)*gNextU;
 }
 static int look1(Key key,int e,int c,int rise,int u){ // exact min charge of one step from (e,key)
    if(c<0)return 0;
    int t=e-rise,cr=int(key>>70),mx=int(key&127);
    if(c==2&&cr)return t*u;
    int x=c==2?1:c/5;
    return (t>=0&&mx>=x?t:t+1)*u;
 }
 static int look2(Key p,int e){ // exact min over the next step's placements of charge + look1 at the step after
    if(gNextC<0)return 0;
    int t=e-gNextRise,cr=int(p>>70); Key key=p&MASK; int best=INF;
    auto after=[&](Key k2,int e2,int ch){best=min(best,ch+look1(k2,e2,gNext2C,gNext2Rise,gNext2U));};
    if(gNextC==2&&cr){after((Key(cr-1)<<70)+key,t,t*gNextU);return best;}
    auto place=[&](int x,int rem){
       Key tag=Key(rem)<<70;
       if(t>=0){int j=0;while(j<70&&((key>>j)&127)>Key(x))j+=7;
          if(j<70&&((key>>j)&127)==Key(x)){Key m=(Key(1)<<j)-1;after(tag+(key&m)+((key>>7)&~m),t,t*gNextU);return;}
          for(int a=0,last=-1;a<j;a+=7){int r=(key>>a)&127;if(r==last)continue;last=r;Key m=(Key(1)<<a)-1;
             after(tag+add((key&m)+((key>>7)&~m),r-x),t,t*gNextU);}}
       after(tag+add(key,20-x),t+1,(t+1)*gNextU);
    };
    if(gNextC==2){place(1,1);place(2,4);}else place(gNextC/5,cr);
    return best;
 }
 void trim(int k,int slack,int e=0){
    if(int(states.size())<=k)return;
    if(sel){ // reorder so that the kept set is states[0..j), then pool the rest exactly as the original
       nCut++;
       vector<pair<array<int,4>,int>> rk; rk.reserve(states.size());
       for(size_t q=0;q<states.size();q++){auto& s=states[q];
          int la=sel==3?look(s,e):sel==5?look2(s.packed,e):sel==4?lambda*nslots(s.packed):0;
          rk.push_back({{s.cost+la,s.cost,nslots(s.packed),-int(s.packed&127)},int(q)});}
       sort(rk.begin(),rk.end());
       vector<char> keep(states.size(),0); int j=0;
       if(sel==2){
          int N=states.size(),cnt[5]={0,0,0,0,0},bud[5],tot=0;
          for(auto& s:states)cnt[int(s.packed>>70)]++;
          for(int r=0;r<5;r++){bud[r]=cnt[r]?max(1,int((long long)(k-1)*cnt[r]/N)):0;tot+=bud[r];}
          for(int r=4;tot>k-1&&r>=0;r--)while(tot>k-1&&bud[r]>0){bud[r]--;tot--;}
          for(auto& p:rk){int r=int(states[p.second].packed>>70);if(bud[r]>0){bud[r]--;keep[p.second]=1;j++;}}
       } else for(auto& p:rk){if(j==k-1)break;keep[p.second]=1;j++;}
       vector<State> a,b; for(size_t q=0;q<states.size();q++)(keep[q]?a:b).push_back(states[q]);
       nKept+=a.size(); a.insert(a.end(),b.begin(),b.end()); states.swap(a);
       int least[5]={INF,INF,INF,INF,INF},cheapest[5]={INF,INF,INF,INF,INF};
       for(size_t q=j;q<states.size();q++){int r=states[q].packed>>70;cheapest[r]=min(cheapest[r],states[q].cost);least[r]=min(least[r],states[q].waste);}
       states.resize(j); nTrims++;
       for(int r=0;r<=4;r++)if(cheapest[r]<INF){int waste=least[r];assert(slack>=2*r+waste);
          states.push_back({(Key(r)<<70)+Key((slack-2*r-waste)/5),cheapest[r],waste});}
       return;
    }
    if(getenv("R7_POOL")) cerr<<"P";
    nth_element(states.begin(),states.begin()+k-1,states.end(),[](State a,State b){return a.cost<b.cost;});
    int cut=states[k-1].cost;
    int least[5]={INF,INF,INF,INF,INF};
    int cheapest[5]={INF,INF,INF,INF,INF},j=0,cw[5]={INF,INF,INF,INF,INF};
    nTrims++;
    nCut++;
    for(auto st:states){
       if(st.cost<cut){states[j++]=st;nKept++;continue;}
       int r=st.packed>>70;
       if(st.cost<cheapest[r]||(st.cost==cheapest[r]&&st.waste<cw[r]))cw[r]=st.waste;
       cheapest[r]=min(cheapest[r],st.cost);least[r]=min(least[r],st.waste);
    }
    for(int r=0;r<5;r++)if(cheapest[r]<INF&&cw[r]>least[r]){nFict++;wasteGap+=cw[r]-least[r];}
    states.resize(j);
    for(int r=0;r<=4;r++)if(cheapest[r]<INF){
        int waste=least[r]; assert(slack>=2*r+waste);
        states.push_back({(Key(r)<<70)+Key((slack-2*r-waste)/5),cheapest[r],waste});
    }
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
 if((argc!=4&&argc!=6)||!(cin>>n)||n<1||n>300000)return 1;
 int stop=argc==6?atoi(argv[4]):0,period=argc==6?atoi(argv[5]):1<<30; if(stop<0||stop>=n||period<1)return 1;
 if(getenv("R7_SEL"))sel=atoi(getenv("R7_SEL")); if(sel<0||sel>5)return 1; if(getenv("R7_LAMBDA"))lambda=atoi(getenv("R7_LAMBDA"));
 threshold=atoi(argv[2]); charge=atoi(argv[3]); if(threshold<3||threshold>5||charge<3||charge>threshold)return 1; k=atoi(argv[1]); if(k<1||k>100000)return 1;
 vector<int> c(n);
 for(auto& x:c)if(!(cin>>x)||x<=0||x>100||(x!=2 && x%5))return 1;
 vector<Layer> cur(threshold,Layer(k)),next(threshold,Layer(k));
 int slack=0;
 struct Far {int cost=INF,waste=INF;};
 array<Far,5> far;
 cur[0].put(0,0);
 long long base=0;
 for(int i=n-1;i>=stop;i--){
    int rise=c[i]>slack,u=i?1:4;
    slack+=100*rise-c[i];
    if(rise)base+=i+4;
    for(auto& v:next)v.clear();
    array<Far,5> f{};
    auto pushFar=[&](int r,int v,int w){

        f[r].cost=min(f[r].cost,v+charge*u);
        f[r].waste=min(f[r].waste,w);
    };
    for(int r=0;r<5;r++)if(far[r].cost<INF){
        auto advance=[&](int credit,int increment){
            int w=far[r].waste+increment;
            pushFar(credit,far[r].cost,w);
            if(rise && slack+100*(threshold-1)>=2*credit+w)
                next[threshold-1].put((Key(credit)<<70)+Key((slack+100*(threshold-1)-2*credit-w)/5),far[r].cost+(threshold-1)*u,w);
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
    far=f;
    if(i>0){gNextC=c[i-1];gNextRise=c[i-1]>slack;gNextU=(i-1)?1:4;}else gNextC=-1;
    if(i>1){int s1=slack+100*gNextRise-c[i-1];gNext2C=c[i-2];gNext2Rise=c[i-2]>s1;gNext2U=(i-2)?1:4;}else gNext2C=-1;
    for(int e=0;e<threshold;e++)next[e].trim(k,slack+100*e,e);
    cur.swap(next);
    if(i%period==0||i==stop){
       int m=INF; size_t ns=0; for(auto f:far)m=min(m,f.cost);
       for(auto& a:cur){ns+=a.states.size();for(auto st:a.states)m=min(m,st.cost);}
       if(argc==6)cout<<"P "<<i<<' '<<m<<' '<<nTrims<<' '<<nKept<<' '<<nCut<<' '<<ns<<'\n';
    }
 }
 int ans=INF; for(auto f:far)ans=min(ans,f.cost);
 for(auto& a:cur)for(auto st:a.states)ans=min(ans,st.cost);
 cout<<base+ans<<'\n';
}
