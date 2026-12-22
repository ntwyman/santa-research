// A1d copy of tools/r7/levels.cpp (= santai@7faa387 levels.cpp). Changes:
//  (1) slot count is a compile-time parameter NSLOT (default 10 = original); credit stored above the slots;
//  (2) optional args STOP PERIOD: stop the scan after index STOP; every PERIOD indices print
//      "P i minPartial pools exits merges trims states" where pools/exits/merges are the relaxation events on the
//      cheapest retained path (counters follow the cost-minimising predecessor; ties keep the first; they never
//      influence any decision);
//  (3) threshold guard raised from 5 to 6: tracked slot sum <= (99+100*5)/5 = 119 < 128 still fits 7 bits (G1 note);
//  (4) R7_POOL marker unchanged.  With NSLOT=10 and 3 args the output is identical to the original.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdlib>
#include <cstdint>
#include <iostream>
#include <vector>
using namespace std;
#ifndef NSLOT
#define NSLOT 10
#endif
using Key=__uint128_t;
constexpr int INF=1000000000;
constexpr int SB=7*NSLOT, LASTSH=7*(NSLOT-1), SECSH=7*(NSLOT-2);
static_assert(SB+3<=128,"key too wide");
static_assert((99+100*5)/5<128,"H=6 slot width");
constexpr Key MASK=(Key(1)<<SB)-1;
bool merged=false; long long nTrims=0;
int threshold,charge;
struct State {Key packed; int cost, waste; int np, nx, nm;};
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
 void put(Key k,int cost,int w=0,int np=0,int nx=0,int nm=0){
    auto hash=k*0x9e3779b97f4a7c15ULL;
    int h=(hash^(hash>>32))&(slots.size()-1);
    while(slots[h]!=-1){
        auto &a=states[slots[h]];
        if(a.packed==k){if(cost<a.cost){a.cost=cost;a.np=np;a.nx=nx;a.nm=nm;}a.waste=min(a.waste,w);return;}
        h=(h+1)&(slots.size()-1);
    }
    slots[h]=states.size();used.push_back(h);states.push_back({k,cost,w,np,nx,nm});
 }
 void trim(int k,int slack){
    if(int(states.size())<=k)return;
    if(getenv("R7_POOL")) cerr<<"P";
    nTrims++;
    nth_element(states.begin(),states.begin()+k-1,states.end(),[](State a,State b){return a.cost<b.cost;});
    int cut=states[k-1].cost;
    int least[5]={INF,INF,INF,INF,INF};
    int cheapest[5]={INF,INF,INF,INF,INF},j=0; State who[5];
    for(auto st:states){
       if(st.cost<cut){states[j++]=st;continue;}
       int r=st.packed>>SB;
       if(st.cost<cheapest[r])who[r]=st;
       cheapest[r]=min(cheapest[r],st.cost);least[r]=min(least[r],st.waste);
    }
    states.resize(j);
    for(int r=0;r<=4;r++)if(cheapest[r]<INF){
        int waste=least[r]; assert(slack>=2*r+waste);
        states.push_back({(Key(r)<<SB)+Key((slack-2*r-waste)/5),cheapest[r],waste,who[r].np+1,who[r].nx,who[r].nm});
    }
 }
};
Key add(Key key,int x){
    if(!x)return key;
    if(key>>LASTSH){
        merged=true;
        int last=key>>LASTSH,second=(key>>SECSH)&127;
        key&=(Key(1)<<LASTSH)-1;
        if(x<=second)x+=last;
        else key=add(key&((Key(1)<<SECSH)-1),last+second);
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
 threshold=atoi(argv[2]); charge=atoi(argv[3]); if(threshold<3||threshold>6||charge<3||charge>threshold)return 1; k=atoi(argv[1]); if(k<1||k>100000)return 1;
 vector<int> c(n);
 for(auto& x:c)if(!(cin>>x)||x<=0||x>100||(x!=2 && x%5))return 1;
 vector<Layer> cur(threshold,Layer(k)),next(threshold,Layer(k));
 int slack=0;
 struct Far {int cost=INF,waste=INF,np=0,nx=0,nm=0;};
 array<Far,5> far;
 cur[0].put(0,0);
 long long base=0;
 for(int i=n-1;i>=stop;i--){
    int rise=c[i]>slack,u=i?1:4;
    slack+=100*rise-c[i];
    if(rise)base+=i+4;
    for(auto& v:next)v.clear();
    array<Far,5> f{};
    auto pushFar=[&](int r,int v,int w,int np,int nx,int nm){
        if(v+charge*u<f[r].cost){f[r].cost=v+charge*u;f[r].np=np;f[r].nx=nx;f[r].nm=nm;}
        f[r].waste=min(f[r].waste,w);
    };
    for(int r=0;r<5;r++)if(far[r].cost<INF){
        auto advance=[&](int credit,int increment){
            int w=far[r].waste+increment;
            pushFar(credit,far[r].cost,w,far[r].np,far[r].nx,far[r].nm);
            if(rise && slack+100*(threshold-1)>=2*credit+w)
                next[threshold-1].put((Key(credit)<<SB)+Key((slack+100*(threshold-1)-2*credit-w)/5),far[r].cost+(threshold-1)*u,w,far[r].np,far[r].nx+1,far[r].nm);
        };
        if(c[i]!=2)advance(r,0);
        else if(r)advance(r-1,0);
        else{advance(1,1);advance(4,0);}
    }
    for(int e=0;e<threshold;e++)for(auto state:cur[e].states){
        Key p=state.packed; int v=state.cost;
        int t=e-rise;
        int credit=p>>SB; int np=state.np,nx=state.nx,nm=state.nm;
        Key key=p&MASK;
        if(c[i]==2 && credit){
            assert(t>=0);
            next[t].put((Key(credit-1)<<SB)+key,v+t*u,state.waste,np,nx,nm);
            continue;
        }
        auto place=[&](int x,int remaining){
            int w=state.waste+(c[i]==2 && x==1);
            Key tag=Key(remaining)<<SB;
            if(t>=0){
                int j=0;
                while(j<SB && ((key>>j)&127)>Key(x))j+=7;
                if(j<SB && ((key>>j)&127)==Key(x)){
                    Key mask=(Key(1)<<j)-1;
                    next[t].put(tag+(key&mask)+((key>>7)&~mask),v+t*u,w,np,nx,nm);
                    return;
                }
                for(int a=0,last=-1;a<j;a+=7){
                    int r=(key>>a)&127;
                    if(r==last)continue;
                    last=r;
                    Key m=(Key(1)<<a)-1;
                    merged=false; Key nk=add((key&m)+((key>>7)&~m),r-x);
                    next[t].put(tag+nk,v+t*u,w,np,nx,nm+merged);
                }
            }
            if(t+1==threshold)pushFar(remaining,v,w,np,nx,nm);
            else {merged=false; Key nk=add(key,20-x); next[t+1].put(tag+nk,v+(t+1)*u,w,np,nx,nm+merged);}
        };
        if(c[i]==2){place(1,1);place(2,4);}
        else place(c[i]/5,credit);
    }
    far=f;
    for(int e=0;e<threshold;e++)next[e].trim(k,slack+100*e);
    cur.swap(next);
    if(argc==6&&(i%period==0||i==stop)){
       int m=INF; size_t ns=0; int bp=0,bx=0,bm=0;
       for(auto& f:far)if(f.cost<m){m=f.cost;bp=f.np;bx=f.nx;bm=f.nm;}
       for(auto& a:cur){ns+=a.states.size();for(auto& st:a.states)if(st.cost<m){m=st.cost;bp=st.np;bx=st.nx;bm=st.nm;}}
       cout<<"P "<<i<<' '<<m<<' '<<bp<<' '<<bx<<' '<<bm<<' '<<nTrims<<' '<<ns<<'\n';
    }
 }
 int ans=INF; for(auto f:far)ans=min(ans,f.cost);
 for(auto& a:cur)for(auto st:a.states)ans=min(ans,st.cost);
 cout<<base+ans<<'\n';
}
