// Physical UB only. Sorted rooms and reservation actions as in A2b/head.cpp.
// Costs of partial histories are volume-relative, never used as a bound.
#include "slots.h"
#include <tuple>
#include <cstdlib>

constexpr int E=14, D=23, N=5*(E+1);
struct Pick {
    Cost score;
    int z,j;
    Key key;
    bool operator<(const Pick& p) const {
        return tie(score,key,z)<tie(p.score,p.key,p.z);
    }
};
int main(){
    int n,W,L,k,tail,free;
    cin>>n>>W>>L>>k>>tail>>free;
    assert(90<=W && W<=110 && W%5==0 && n>0 && k>0 && tail>0);
    vector<int> s(n),rise(n),slack(n);
    for(int& x:s){cin>>x; assert(x==2 || (0<x && x<=W && x%5==0));}
    int v=0;
    for(int i=n-1;i>=0;--i){
        rise[i]=s[i]>v;
        v+=W*rise[i]-s[i]; slack[i]=v;
    }
    // Forecast excess if volume rises are used as soon as possible.
    vector<array<Cost,E+1>> future(n);
    future[0].fill(0);
    for(int i=1;i<n;++i) for(int e=0;e<=E;++e){
        int t=max(0,e-rise[i-1]);
        future[i][e]=t*(i==1?L+1:1)+future[i-1][t];
    }
    vector<Layer> cur(N),next(N);
    vector<Pick> order;
    vector<vector<uint32_t>> trace(n);
    cur[0].put(0,0,0,0);
    uint64_t visited=0;
    int width=0;
    for(int i=n-1;i>=0;--i){
        int step=i?1:L+1;
        for(auto& a:next)a.clear();
        uint32_t p=0;
        for(int z=0;z<N;++z)for(const auto& a:cur[z].rows){
            assert(p<(1u<<26));
            uint32_t from=(p++)<<6;
            int t=z/5-rise[i],credit=z%5;
            Cost val=a.cost+t*step;
            if(s[i]==2 && credit){
                assert(t>=0);
                next[t*5+credit-1].put(a.key,val,t,from|31);
                continue;
            }
            if(dominated(cur[z],a))continue;
            auto place=[&](int x,int after){
                uint32_t tag=from|(s[i]==2 && x==2?32:0);
                if(t>=0){
                    auto& dest=next[t*5+after];
                    int j=0;
                    while(slot(a.key,j) && slot(a.key,j)<x)++j;
                    if(slot(a.key,j)==x){
                        dest.put(erase_at(a.key,j),val,t,tag|x);
                        return;
                    }
                    for(int last=0;slot(a.key,j);++j){
                        int room=slot(a.key,j);
                        if(room==last)continue;
                        last=room;
                        dest.put(insert_room(erase_at(a.key,j),room-x),val,t,tag|room);
                    }
                }
                if(t<E && (x==W/5 || !slot(a.key,D-1)))
                    next[(t+1)*5+after].put(insert_room(a.key,W/5-x),val+step,t+1,tag);
            };
            if(s[i]==2){
                if(i<free)place(1,1);
                place(2,4);
            }else place(s[i]/5,credit);
        }
        int cap=i<free?tail:k;
        order.clear();
        for(int z=0;z<N;++z)for(int j=0;j<(int)next[z].rows.size();j++){
            auto& a=next[z].rows[j];
            order.push_back({a.cost+future[i][z/5],z,j,a.key});
        }
        if(order.empty()){cout<<"-1\n";return 0;}
        if((int)order.size()>cap){
            nth_element(order.begin(),order.begin()+cap,order.end());
            order.resize(cap);
        }
        for(auto& a:cur)a.clear();
        for(const auto &x:order){
            auto &a=next[x.z].rows[x.j];
            cur[x.z].put(a.key,a.cost,a.level,a.parent);
        }
        for(const auto& a:cur)for(const auto &r:a.rows)trace[i].push_back(r.parent);
        width=max(width,int(order.size()));
        visited+=order.size();
    }
    Cost best=INF;
    int at=0,j=0;
    for(const auto& a:cur)for(const auto &r:a.rows){
        if(r.cost<best){best=r.cost;at=j;}
        ++j;
    }
    cout<<best<<" "<<visited<<" "<<width<<"\n";
    for(const auto &t:trace){
        uint32_t code=t.at(at);
        cout<<(code&63)<<" ";
        at=code>>6;
    }
    cout<<"\n";
}
