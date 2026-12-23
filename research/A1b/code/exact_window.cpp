// A1b exact suffix-window floor. Computes E(a) = min over ALL plans P of sum_{t>=a} u_t x_t(P)
// (u_0 = 4, else 1) for the canonical alphabet (2 or multiples of 5, W=100).
// Transitions follow santai@7faa387 levels.cpp (reservation game + exact-fill exchange), but with
// NO trim, NO aggregate level, and 31 uint8 slots. Any relaxation that is still forced is COUNTED
// (merges when >15 slots; drops when e>EMAX) and must be 0 for the result to be exact.
// Pruning: a state at index i with cost c and level e is dropped iff c + h(i,e) > U, where
// h(i,e) = sum_{t=a}^{i-1} max(0, e - #rises in [t,i)) is a valid lower bound on its remaining
// partial charges. If some plan has partial value <= U, the optimum path survives, so the
// returned min is exact whenever min <= U. (If min > U is printed as INF, the floor is > U.)
// EW_BEAM=B (env): keep only the B cheapest states per excess level per step, no pooling. Then every surviving value is
// attained by a real reservation path (if merges=0), so the result is an UPPER bound on E(a), not a floor.
// Usage: exact_window A U EMAX < "n c0 c1 ..."   Output: "a E states_max merges drops cpu"
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <iostream>
#include <vector>
using namespace std;
#include <cstring>
#include <string>
constexpr int NS = 31;                       // up to 31 slots (uint8, non-increasing, 0-terminated); byte 31 = credit
struct Key { uint8_t b[32]; };
static inline bool operator==(const Key& x, const Key& y) { return !memcmp(x.b, y.b, 32); }
static inline bool operator!=(const Key& x, const Key& y) { return !(x == y); }
static inline bool operator<(const Key& x, const Key& y) { return memcmp(x.b, y.b, 32) < 0; }
struct St { Key key; int cost, waste; uint8_t e; };
long long merges = 0, drops = 0, beamCuts = 0; int BEAM = 0; int maxSlots = 0;
static inline int slot(const Key& k, int q) { return q < NS ? k.b[q] : 0; }
static inline int credit(const Key& k) { return k.b[31]; }
static Key withCredit(Key k, int r) { k.b[31] = uint8_t(r); return k; }
static Key ins(Key key, int x) {             // insert value x>0 keeping non-increasing order
    if (!x) return key;
    int v[NS + 1], m = 0;
    for (int q = 0; q < NS; q++) { int s = key.b[q]; if (!s) break; v[m++] = s; }
    v[m++] = x;
    sort(v, v + m, greater<int>());
    if (m > NS) { merges++; v[m - 2] += v[m - 1]; m--; sort(v, v + m, greater<int>()); }
    maxSlots = max(maxSlots, m);
    Key r{}; r.b[31] = key.b[31];
    for (int q = 0; q < m; q++) { assert(v[q] < 256); r.b[q] = uint8_t(v[q]); }
    return r;
}
static Key del(Key key, int q) {             // remove slot q
    for (int z = q; z < NS - 1; z++) key.b[z] = key.b[z + 1];
    key.b[NS - 1] = 0; return key;
}
int main(int argc, char** argv) {
    if (argc != 4 && argc != 5) return 1;
    int a = atoi(argv[1]), U = atoi(argv[2]), EMAX = atoi(argv[3]);
    // Optional ULAST: weight of the excess at index a (conditional mode); zero sizes allowed = absent items.
    int ULAST = argc == 5 ? atoi(argv[4]) : -1; bool zeros = argc == 5;
    if (getenv("EW_BEAM")) BEAM = atoi(getenv("EW_BEAM")); // >0: beam (upper bound, real paths only)
    if (EMAX < 1 || EMAX > 11) return 1;     // tracked slack <= 99+100*11 = 1199 -> slot sum <= 239 < 256
    int n; cin >> n; vector<int> c(n);
    for (auto& x : c) if (!(cin >> x) || x < 0 || (x == 0 && !zeros) || x > 100 || (x != 2 && x % 5)) return 1;
    if (a < 0 || a >= n) return 1;
    // rises and slack
    vector<int> rise(n), slackAfter(n);
    { int s = 0; for (int i = n - 1; i >= 0; i--) { rise[i] = c[i] > s; s += 100 * rise[i] - c[i]; slackAfter[i] = s; } }
    auto h = [&](int i, int e) -> long long { // sum_{t=a}^{i-1} max(0, e - R(t,i))
        long long res = 0; int R = 0;
        for (int pos = i - 1; pos >= a; pos--) { R += rise[pos]; if (R >= e) break; res += (long long)(e - R) * ((pos == a && ULAST >= 0) ? ULAST : 1); }
        return res;
    };
    vector<St> cur{{Key{}, 0, 0, 0}}, nxt;
    size_t smax = 1;
    for (int i = n - 1; i >= a; i--) {
        int r_ = rise[i], u = (i == a && ULAST >= 0) ? ULAST : (i ? 1 : 4), s = slackAfter[i];
        long long hh[12]; for (int e = 0; e <= EMAX; e++) hh[e] = h(i, e);
        nxt.clear();
        auto push = [&](Key k, int e, int cost, int w) {
            if (e > EMAX) { drops++; return; }
            if (cost + hh[e] > U) return;
            assert(w >= 0);
            nxt.push_back({k, cost, w, uint8_t(e)});
        };
        for (auto& st : cur) {
            int e = st.e, t = e - r_, cr = credit(st.key); Key key = st.key; int v = st.cost;
            if (c[i] == 0) { push(key, e, v + e * u, st.waste); continue; } // absent item: rise=0, stay
            if (c[i] == 2 && cr) { assert(t >= 0); push(withCredit(key, cr - 1), t, v + t * u, st.waste); continue; }
            auto place = [&](int x, int remaining) {
                int w = st.waste + (c[i] == 2 && x == 1);
                key = withCredit(key, remaining);
                if (t >= 0) {
                    int q = 0; while (q < NS && slot(key, q) > x) q++;
                    if (q < NS && slot(key, q) == x) { push(del(key, q), t, v + t * u, w); return; } // exact fill (exclusive)
                    for (int p = 0, last = -1; p < q; p++) {
                        int sv = slot(key, p); if (sv == last) continue; last = sv;
                        push(ins(del(key, p), sv - x), t, v + t * u, w);
                    }
                }
                push(ins(key, 20 - x), t + 1, v + (t + 1) * u, w);
            };
            if (c[i] == 2) { place(1, 1); place(2, 4); } else place(c[i] / 5, cr);
        }
        sort(nxt.begin(), nxt.end(), [](const St& x, const St& y) {
            return x.e != y.e ? x.e < y.e : x.key != y.key ? x.key < y.key : x.cost < y.cost; });
        size_t o = 0;
        for (size_t q = 0; q < nxt.size(); q++) {
            if (o && nxt[o - 1].e == nxt[q].e && nxt[o - 1].key == nxt[q].key) { assert(nxt[o - 1].waste == nxt[q].waste); continue; }
            nxt[o++] = nxt[q];
        }
        nxt.resize(o);
        if (BEAM > 0) { // primal mode: per level e keep the BEAM cheapest states (NO pooling) -> upper bound on E
            vector<St> kept; size_t p = 0; bool cut = false;
            while (p < nxt.size()) {
                size_t q = p; while (q < nxt.size() && nxt[q].e == nxt[p].e) q++;   // nxt sorted by e first
                if (q - p > size_t(BEAM)) {
                    nth_element(nxt.begin() + p, nxt.begin() + p + BEAM, nxt.begin() + q,
                                [](const St& x, const St& y) { return x.cost < y.cost; });
                    kept.insert(kept.end(), nxt.begin() + p, nxt.begin() + p + BEAM); cut = true;
                } else kept.insert(kept.end(), nxt.begin() + p, nxt.begin() + q);
                p = q;
            }
            if (cut) beamCuts++;
            nxt.swap(kept);
        }
        // slack-equation check on every state
        for (auto& st : nxt) { int sum = 0; for (int q = 0; q < NS; q++) sum += slot(st.key, q);
            assert(5 * sum + 2 * credit(st.key) + st.waste == s + 100 * st.e); }
        cur.swap(nxt); smax = max(smax, cur.size());
    }
    int best = 1 << 30; for (auto& st : cur) best = min(best, st.cost);
    printf("%d %s %zu %lld %lld maxslots=%d beamcuts=%lld\n", a, best == (1 << 30) ? "INF" : to_string(best).c_str(), smax, merges, drops, maxSlots, beamCuts);
}
