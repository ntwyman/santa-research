#pragma once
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
