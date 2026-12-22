// Prefix neighborhoods with spare capacity. On twos, buy either
// a five-pound pair or a ten-pound packet when no credit remains.
#include "residual.h"

int main() {
    int n, width, cap;
    Cost limit;
    if (!(cin>>n>>width>>cap>>limit) || n<=0 || width<1 || width>17 ||
        cap<0 || cap>5) return 1;
    vector<int> pos(n+1,-4), weight(n), rises(n);
    int mass=0;
    Cost base=0;
    for (int i=0; i<n; ++i) {
        if (!(cin>>pos[i]>>weight[i]) || (i && pos[i]>=pos[i-1]) || pos[i]<0 ||
            weight[i]<=0 || weight[i]>45 || (weight[i]!=2 && weight[i]%5)) return 1;
        int old=(mass+99)/100;
        mass+=weight[i];
        rises[i]=(mass+99)/100-old;
        if (rises[i]) base+=pos[i]+4;
    }
    vector<Layer> cur(5*(cap+1)), next(cur.size());
    cur[0].put(0,0,0,0);
    vector<vector<uint32_t>> trace;
    size_t peak=0, visited=0;
    for (int i=0; i<n; ++i) {
        int step=pos[i]-pos[i+1];
        for (auto &layer:next) layer.clear();
        uint32_t p=0;
        for (int z=0; z<(int)cur.size(); ++z) for (auto &r:cur[z].rows) {
            assert(p<(1u<<26));
            uint32_t prior=(p++)<<6;
            if (dominated(cur[z],r)) continue;
            int t=z/5-rises[i], credit=z%5;
            Cost cost=r.cost+Cost(t)*step;
            if (cost>limit) continue;
            if (weight[i]==2 && credit) {
                assert(t>=0);
                next[t*5+credit-1].put(r.key,cost,t,prior|31);
                continue;
            }
            auto place=[&](int x,int after) {
                // Record ten vs five in bit 5 only on a newly prepaid two.
                uint32_t tag=prior | (weight[i]==2 && x==2 ? 32 : 0);
                Key k=r.key;
                if (t>=0) {
                    auto &dest=next[t*5+after];
                    int j=0;
                    while (slot(k,j) && slot(k,j)<x) ++j;
                    if (slot(k,j)==x) {
                        dest.put(erase_at(k,j),cost,t,tag|x);
                        return;
                    }
                    for (int last=0; slot(k,j); ++j) {
                        int y=slot(k,j);
                        if (last==y) continue;
                        last=y;
                        dest.put(insert_room(erase_at(k,j),y-x),cost,t,tag|y);
                    }
                }
                if (t+1<=cap && cost+step<=limit && !slot(k,width-1))
                    next[(t+1)*5+after].put(insert_room(k,20-x),cost+step,t+1,tag);
            };
            if (weight[i]!=2) place(weight[i]/5,credit);
            else {place(1,1); place(2,4);}
        }
        swap(cur,next);
        auto &back=trace.emplace_back();
        for (auto &layer:cur) for (auto &r:layer.rows) back.push_back(r.parent);
        peak=max(peak,back.size());
        visited+=back.size();
    }
    Cost best=INF;
    uint32_t at=0,p=0;
    for (auto &layer:cur) for (auto &r:layer.rows) {
        if (r.cost<best) {best=r.cost; p=at;}
        ++at;
    }
    cout<<base<<" "<<peak<<" "<<visited<<" ";
    if (best==INF) {cout<<"-1\n"; return 0;}
    cout<<best<<"\n";
    vector<int> actions(n);
    for (int i=n-1; i>=0; --i) {
        uint32_t back=trace[i][p];
        actions[i]=back&63;
        p=back>>6;
    }
    for (int a:actions) cout<<a<<" ";
    cout<<"\n";
}
