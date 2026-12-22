// Lower estimate only. For each layer start from one slot containing all
// current room. Retain up to 4 rooms through e=2 and abstract e>=3.
struct Future {
    const vector<int> &pos, &need, &rises, &slack;
    vector<array<Cost,7>> floor;
    vector<Layer> memo;
    Cost value(int i, Key k, int e) {
        if (i==(int)need.size() || e>2) return floor[i][e];
        Layer &cache=memo[i];
        int h=cache.table[cache.locate(k)];
        if (h!=-1) return cache.rows[h].cost;
        int x=need[i], t=e-rises[i], step=pos[i]-pos[i+1];
        Cost best=INF;
        for (int j=0, last=0; slot(k,j); ++j) {
            int y=slot(k,j);
            if (y<x || y==last) continue;
            last=y;
            assert(t>=0);
            best=min(best,Cost(t)*step+value(i+1,insert_room(erase_at(k,j),y-x),t));
        }
        Key opened=insert_room(k,20-x);
        if (slot(opened,4)) opened=insert_room(opened>>14,slot(opened,0)+slot(opened,1));
        best=min(best,Cost(t+1)*step+value(i+1,opened,t+1));
        cache.put(k,best,e,0);
        return best;
    }
    void init(int n) {
        floor.resize(n+1);
        memo.resize(n);
        floor[n].fill(INF);
        floor[n][0]=0;
        for (int i=n-1; i>=0; --i) {
            int step=pos[i]-pos[i+1];
            // At e>=3 stay at charge 3, or exit on a rise to one slot at e=2.
            floor[i][3]=Cost(3)*step+floor[i+1][3];
            if (rises[i]) floor[i][3]=min(floor[i][3],Cost(2)*step+floor[i+1][2]);
            for (int e=4; e<=6; ++e) {
                int t=e-rises[i];
                floor[i][e]=Cost(t)*step+floor[i+1][t];
            }
            for (int e=0; e<=2; ++e)
                floor[i][e]=value(i,(i?slack[i-1]:0)+20*e,e);
        }
        memo.clear();
    }
};
