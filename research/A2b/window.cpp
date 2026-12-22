// Full windows. Charge excess over the volume profile of size-10 packets.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <limits>
#include <vector>
using namespace std;
using Key = __uint128_t;
using Cost = int64_t;
constexpr Cost INF = numeric_limits<Cost>::max() / 4;

// Positive residuals in five-pound units, smallest at the low end.
int slot(Key k, int j) { return (k >> (7*j)) & 127; }
Key erase_at(Key k, int j) {
    Key mask = (Key(1) << (7*j))-1;
    return (k & mask) | ((k >> 7) & ~mask);
}
Key insert_room(Key k, int x) {
    if (!x) return k;
    assert(0 < x && x < 128);
    int j=0;
    while (slot(k,j) && slot(k,j)<x) ++j;
    Key mask=(Key(1) << (7*j))-1;
    return (k & mask) | (Key(x) << (7*j)) | ((k & ~mask) << 7);
}
struct State { Key key; Cost cost; int level; uint32_t parent; };
struct Layer {
    vector<int> table = vector<int>(1024,-1), used;
    vector<State> rows;
    void clear() {
        for (auto h:used) table[h]=-1;
        used.clear();
        rows.clear();
    }
    int locate(Key k) const {
        uint64_t t=(uint64_t(k)^uint64_t(k>>64))*0x9e3779b97f4a7c15ULL;
        size_t h=(t^(t>>32)) & (table.size()-1);
        while (table[h]!=-1 && rows[table[h]].key!=k) h=(h+1)&(table.size()-1);
        return h;
    }
    void put(Key k, Cost cost, int level, uint32_t parent) {
        if (2*rows.size() >= table.size()) {
            table.assign(table.size()*2,-1);
            used.clear();
            for (int i=0; i<(int)rows.size(); ++i) {
                int h=locate(rows[i].key);
                table[h]=i;
                used.push_back(h);
            }
        }
        int h=locate(k);
        if (table[h]==-1) {
            table[h]=rows.size();
            used.push_back(h);
            rows.push_back({k,cost,level,parent});
        } else {
            auto &old=rows[table[h]];
            assert(old.level==level);
            if (cost<old.cost) {old.cost=cost; old.parent=parent;}
        }
    }
};

// A coarser state can take all future contents assigned to the two merged
// slots and opens no more groups. Strictly fewer slots makes this acyclic.
bool dominated(const Layer &layer, const State &r) {
    int prior=0;
    for (int a=0; slot(r.key,a+1); ++a) {
        int x=slot(r.key,a);
        if (x==prior) continue;
        prior=x;
        Key reduced=erase_at(r.key,a);
        int prev=0;
        for (int b=a; slot(reduced,b); ++b) {
            int y=slot(reduced,b);
            if (x+y>19) break;
            if (y==prev) continue;
            prev=y;
            Key merged=insert_room(erase_at(reduced,b),x+y);
            int h=layer.table[layer.locate(merged)];
            if (h!=-1 && layer.rows[h].cost<=r.cost) return true;
        }
    }
    return false;
}

// Cost-to-go relaxation: retain physical states at e=0. At positive
// excess forget room locations. Allow return to one coalesced slot on
// any eligible rise. The table at level e>=1 covers all excesses >=e.
struct Future {
    const vector<int> &pos, &need, &rises, &slack;
    vector<array<Cost,7>> floor;
    vector<Layer> memo;
    Cost tight(int i, Key k) {
        if (i==(int)need.size()) return 0;
        Layer &cache=memo[i];
        int h=cache.table[cache.locate(k)];
        if (h!=-1) return cache.rows[h].cost;
        int x=need[i];
        Cost best=INF;
        if (rises[i]) best=tight(i+1,insert_room(k,20-x));
        else {
            best=pos[i]-pos[i+1]+floor[i+1][1];
            for (int j=0,last=0; slot(k,j); ++j) {
                int y=slot(k,j);
                if (y<x || y==last) continue;
                last=y;
                best=min(best,tight(i+1,insert_room(erase_at(k,j),y-x)));
            }
        }
        cache.put(k,best,0,0);
        return best;
    }
    void init(int n) {
        floor.resize(n+1);
        memo.resize(n);
        floor[n].fill(INF);
        floor[n][0]=0;
        for (int i=n-1; i>=0; --i) {
            int step=pos[i]-pos[i+1];
            floor[i][0]=tight(i,i?slack[i-1]:0);
            floor[i][1]=step+floor[i+1][1];
            if (rises[i]) floor[i][1]=min(floor[i][1],floor[i+1][0]);
            for (int e=2; e<=6; ++e) {
                int t=e-rises[i];
                floor[i][e]=Cost(t)*step+floor[i+1][t];
            }
        }
        memo.clear();
    }
};

int main() {
    int n, width, cap, relax;
    Cost limit;
    if (!(cin>>n>>width>>cap>>relax>>limit) || n<=0 || width<1 || width>17 ||
        cap<0 || cap>5 || limit<0) return 1;
    vector<int> pos(n+1,-4), need(n), rises(n), slack(n);
    int mass=0;
    Cost base=0;
    for (int i=0; i<n; ++i) {
        if (!(cin>>pos[i]>>need[i]) || (i && pos[i]>=pos[i-1]) || pos[i]<0 ||
            need[i]<=0 || need[i]>20) return 1;
        int old=(mass+19)/20;
        mass+=need[i];
        rises[i]=(mass+19)/20-old;
        slack[i]=(20-mass%20)%20;
        if (rises[i]) base+=pos[i]+4;
    }
    assert(mass%20==0);
    Future future{pos,need,rises,slack,{},{}};
    future.init(n);
    Layer cur, next;
    cur.put(0,0,0,0);
    vector<vector<uint32_t>> trace;
    Cost far=INF;
    size_t peak=0, visited=0;
    int remaining=mass/20;
    for (int i=0; i<n; ++i) {
        int x=need[i], rise=rises[i], step=pos[i]-pos[i+1];
        remaining-=rise;
        next.clear();
        Cost aged=INF;
        if (relax && far<INF) {
            if (remaining>cap) aged=far+Cost(cap+1)*step;
            if (rise && remaining>=cap)
                next.put(slack[i]+20*cap,far+Cost(cap)*step,cap,0);
        }
        for (uint32_t p=0; p<cur.rows.size(); ++p) {
            const State &r=cur.rows[p];
            if (r.cost+future.floor[i][r.level]>limit) continue;
            if (!relax && dominated(cur,r)) continue;
            int e=r.level-rise;
            Key k=r.key;
            Cost cost=r.cost+Cost(e)*step;
            if (e>remaining || cost>limit) continue;
            assert(p<(1u<<25));
            if (e>=0 && cost+future.floor[i+1][e]<=limit) {
                int j=0;
                while (slot(k,j) && slot(k,j)<x) ++j;
                if (slot(k,j)==x) {
                    next.put(erase_at(k,j),cost,e,(p<<7)|x);
                    continue;
                }
                int last=-1;
                for (; slot(k,j); ++j) {
                    int room=slot(k,j);
                    if (room==last) continue;
                    last=room;
                    next.put(insert_room(erase_at(k,j),room-x),cost,e,(p<<7)|room);
                }
            }
            if (e+1>remaining || cost+step+future.floor[i+1][e+1]>limit) continue;
            if (e+1>cap) {
                if (relax) aged=min(aged,cost+step);
                continue;
            }
            if (x<20 && slot(k,width-1)) {
                if (!relax) continue;
                // Coalesce the two smallest among all width+1 rooms.
                Key tmp=insert_room(k,20-x);
                k=insert_room(tmp>>14,slot(tmp,0)+slot(tmp,1));
            } else k=insert_room(k,20-x);
            next.put(k,cost+step,e+1,p<<7);
        }
        far=aged;
        peak=max(peak,next.rows.size());
        visited+=next.rows.size();
        if (!relax) {
            auto &back=trace.emplace_back();
            back.reserve(next.rows.size());
            for (auto &r:next.rows) back.push_back(r.parent);
        }
        swap(cur,next);
    }
    cout<<base<<" "<<peak<<" "<<visited<<" ";
    if (cur.rows.empty()) {cout<<"-1\n"; return 0;}
    assert(cur.rows.size()==1 && cur.rows[0].key==0);
    cout<<cur.rows[0].cost<<"\n";
    if (!relax) {
        vector<int> actions(n);
        uint32_t p=0;
        for (int i=n-1; i>=0; --i) {
            uint32_t back=trace[i][p];
            actions[i]=back&127;
            p=back>>7;
        }
        for (auto a:actions) cout<<a<<" ";
        cout<<"\n";
    }
}
