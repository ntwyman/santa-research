// A4b physical beam: a feasible partition for sizes in {2} U 5Z, W % 5 == 0.
// Same reservation transitions as cert.cpp (exact fill on, no seeds, no merges);
// keeps the K best states per cut by price + volume projection; traceback.
// Usage: beam --W W --L L --K K --E E --D D [--pairs-below P] < input(n sizes) > plan.json
#include <algorithm>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <ctime>
#include <string>
#include <vector>
#include <sys/resource.h>
typedef long long ll;
static const ll INF = (ll)1 << 60;

#define CHECK(cond)                                                              \
  do {                                                                           \
    if (!(cond)) {                                                               \
      fprintf(stderr, "CHECK failed %s:%d: %s\n", __FILE__, __LINE__, #cond);    \
      abort();                                                                   \
    }                                                                            \
  } while (0)

// ---------------------------------------------------------------- state key
// Rooms are in units of five.  Rooms 1..NCNT-1 are stored as multiplicities;
// rooms >= NCNT (seed rooms, merged rooms) in a short descending list.
static const int NCNT = 24, NBIG = 2;
struct Key {
  uint8_t cnt[NCNT];   // cnt[y] for y = 1..NCNT-1; cnt[0] always 0
  uint16_t big[NBIG];  // rooms >= NCNT, descending, zero padded
  uint8_t e, c;        // excess, outstanding credit
  uint16_t sum;        // total room units (derived from the above)
};
static_assert(sizeof(Key) == 32, "key layout");

static inline bool key_eq(const Key& a, const Key& b) { return memcmp(&a, &b, 32) == 0; }
static inline uint64_t key_hash(const Key& k) {
  uint64_t w[4];
  memcpy(w, &k, 32);
  uint64_t h = w[0] * 0x9E3779B97F4A7C15ULL;
  h ^= (w[1] + 0x632BE59BD9B4E019ULL) * 0xC2B2AE3D27D4EB4FULL;
  h = (h ^ (h >> 29)) * 0xBF58476D1CE4E5B9ULL;
  h ^= (w[2] + 0x8CB92BA72F3D8DD7ULL) * 0x94D049BB133111EBULL;
  h ^= (w[3] + 0x165667B19E3779F9ULL) * 0x9E3779B97F4A7C15ULL;
  h ^= h >> 31;
  h *= 0xD6E8FEB86659FD93ULL;
  h ^= h >> 32;
  return h;
}
static inline int nrooms(const Key& k) {
  int r = 0;
  for (int y = 1; y < NCNT; y++) r += k.cnt[y];
  for (int j = 0; j < NBIG; j++) r += k.big[j] != 0;
  return r;
}
static inline void remove_room(Key& k, int y) {
  if (y < NCNT) {
    CHECK(k.cnt[y] > 0);
    k.cnt[y]--;
  } else {
    int j = 0;
    while (j < NBIG && k.big[j] != y) j++;
    CHECK(j < NBIG);
    for (; j + 1 < NBIG; j++) k.big[j] = k.big[j + 1];
    k.big[NBIG - 1] = 0;
  }
  k.sum -= y;
}
// returns false if the big-room list would overflow
static inline bool add_room(Key& k, int y) {
  if (y <= 0) return true;
  if (y < NCNT) {
    if (k.cnt[y] == 255) return false;  // multiplicity overflow
    k.cnt[y]++;
  } else {
    if (k.big[NBIG - 1] != 0) return false;
    int j = NBIG - 1;
    while (j > 0 && k.big[j - 1] < y) {
      k.big[j] = k.big[j - 1];
      j--;
    }
    k.big[j] = (uint16_t)y;
  }
  k.sum += y;
  return true;
}
static inline bool has_room(const Key& k, int y) {
  if (y < NCNT) return k.cnt[y] > 0;
  for (int j = 0; j < NBIG; j++)
    if (k.big[j] == y) return true;
  return false;
}
// the two smallest rooms (k must have at least two)
static void two_smallest(const Key& k, int& y1, int& y2) {
  int got = 0, ys[2] = {0, 0};
  for (int y = 1; y < NCNT && got < 2; y++)
    for (int m = 0; m < k.cnt[y] && got < 2; m++) ys[got++] = y;
  for (int j = NBIG - 1; j >= 0 && got < 2; j--)
    if (k.big[j]) ys[got++] = k.big[j];
  CHECK(got == 2);
  y1 = ys[0];
  y2 = ys[1];
}

// ---------------------------------------------------------------- hash table
struct Table {
  std::vector<Key> keys;
  std::vector<ll> price;
  std::vector<uint32_t> slot;  // index+1, 0 = empty
  uint64_t mask = 0;
  void reset(size_t expect) {
    keys.clear();
    price.clear();
    size_t cap = 1024;
    while (cap < 2 * expect + 16) cap <<= 1;
    slot.assign(cap, 0);
    mask = cap - 1;
  }
  size_t size() const { return keys.size(); }
  long find(const Key& k) const {
    uint64_t p = key_hash(k) & mask;
    for (;;) {
      uint32_t s = slot[p];
      if (!s) return -1;
      if (key_eq(keys[s - 1], k)) return (long)s - 1;
      p = (p + 1) & mask;
    }
  }
  void grow() {
    size_t cap = slot.size() * 2;
    slot.assign(cap, 0);
    mask = cap - 1;
    for (size_t i = 0; i < keys.size(); i++) {
      uint64_t p = key_hash(keys[i]) & mask;
      while (slot[p]) p = (p + 1) & mask;
      slot[p] = (uint32_t)(i + 1);
    }
  }
  // keep the lowest price per key; returns true if the key was new
  bool insert_min(const Key& k, ll pr) {
    uint64_t p = key_hash(k) & mask;
    for (;;) {
      uint32_t s = slot[p];
      if (!s) break;
      if (key_eq(keys[s - 1], k)) {
        if (pr < price[s - 1]) price[s - 1] = pr;
        return false;
      }
      p = (p + 1) & mask;
    }
    CHECK(keys.size() < 0xFFFFFFF0u);
    keys.push_back(k);
    price.push_back(pr);
    slot[p] = (uint32_t)keys.size();
    if (2 * keys.size() > slot.size()) grow();
    return true;
  }
  void rebuild_index() {
    size_t cap = 1024;
    while (cap < 2 * keys.size() + 16) cap <<= 1;
    slot.assign(cap, 0);
    mask = cap - 1;
    for (size_t i = 0; i < keys.size(); i++) {
      uint64_t p = key_hash(keys[i]) & mask;
      while (slot[p]) p = (p + 1) & mask;
      slot[p] = (uint32_t)(i + 1);
    }
  }
};


int main(int argc, char** argv) {
  ll W = 100, L = 3, K = 1024;
  int E = 14, D = 23;
  long pairs_below = -1;  // allow size-5 pair reservations only for i < this (-1: everywhere)
  for (int a = 1; a + 1 < argc; a += 2) {
    std::string s = argv[a];
    ll v = atoll(argv[a + 1]);
    if (s == "--W") W = v; else if (s == "--L") L = v; else if (s == "--K") K = v;
    else if (s == "--E") E = (int)v; else if (s == "--pairs-below") pairs_below = (long)v; else if (s == "--D") D = (int)v;
    else { fprintf(stderr, "bad arg %s\n", s.c_str()); return 2; }
  }
  CHECK(W % 5 == 0 && W >= 10 && W <= 5 * NCNT && E >= 0 && E <= 250 && D >= 1 && K >= 1);  // D may exceed 255: per-size counts are capped instead
  const int RU = (int)(W / 5);
  long n;
  CHECK(scanf("%ld", &n) == 1 && n > 0);
  std::vector<int> a(n);
  for (auto& x : a) { CHECK(scanf("%d", &x) == 1); CHECK(x == 2 || (x >= 5 && x <= W && x % 5 == 0)); }
  std::vector<ll> S(n + 1, 0), V(n + 1, 0), s(n + 1, 0), r(n + 1, 0);
  for (long i = n - 1; i >= 0; i--) S[i] = S[i + 1] + a[i];
  for (long i = 0; i <= n; i++) { V[i] = (S[i] + W - 1) / W; s[i] = W * V[i] - S[i]; }
  for (long i = 0; i < n; i++) r[i] = V[i] - V[i + 1];
  auto u = [&](long i) -> ll { return i == 0 ? L + 1 : 1; };
  const int EH = E + 2;
  std::vector<ll> PR((size_t)(n + 1) * EH, 0);  // projected future excess cost
  for (long i = 1; i <= n; i++)
    for (int e = 0; e < EH; e++) {
      ll t = std::max<ll>(0, e - r[i - 1]);
      PR[(size_t)i * EH + e] = u(i - 1) * t + PR[(size_t)(i - 1) * EH + t];
    }
  // per-cut traceback: parent index into previous kept list, action code
  std::vector<std::vector<uint32_t>> par(n);
  std::vector<std::vector<uint8_t>> act(n);
  Table prev, cur;
  prev.reset(16);
  Key k0; memset(&k0, 0, sizeof k0);
  prev.insert_min(k0, 0);
  std::vector<uint32_t> cpar; std::vector<uint8_t> cact;
  std::vector<std::pair<ll, uint32_t>> rank;
  ll dropped = 0, peak = 0;
  for (long i = n - 1; i >= 0; i--) {
    const ll ui = u(i), ri = r[i];
    cur.reset(prev.size() * 4 + 64);
    cpar.clear(); cact.clear();
    auto emit = [&](const Key& k2, ll e2, ll d2, uint32_t p, uint8_t ac) {
      if (e2 > E) { dropped++; return; }
      Key kk = k2; kk.e = (uint8_t)e2;
      size_t before = cur.size();
      long f = cur.find(kk);
      if (f >= 0) {
        if (d2 < cur.price[f]) { cur.price[f] = d2; cpar[f] = p; cact[f] = ac; }
        return;
      }
      cur.insert_min(kk, d2);
      CHECK(cur.size() == before + 1);
      cpar.push_back(p); cact.push_back(ac);
    };
    auto place = [&](const Key& k, ll d, ll t, int x, int c2, uint32_t p, uint8_t flag) {
      if (t >= 0) {
        if (has_room(k, x)) {
          Key k2 = k; k2.c = (uint8_t)c2; remove_room(k2, x);
          emit(k2, t, d + ui * t, p, (uint8_t)(x | flag));
          return;
        }
        for (int y = x + 1; y < NCNT; y++) {
          if (!k.cnt[y]) continue;
          Key k2 = k; k2.c = (uint8_t)c2; remove_room(k2, y);
          if (!add_room(k2, y - x)) { dropped++; continue; }
          emit(k2, t, d + ui * t, p, (uint8_t)(y | flag));
        }
      }
      Key k2 = k; k2.c = (uint8_t)c2;
      if (RU - x > 0) {
        if (nrooms(k2) >= D) { dropped++; return; }
        if (!add_room(k2, RU - x)) { dropped++; return; }
      }
      emit(k2, t + 1, d + ui * (t + 1), p, (uint8_t)(0 | flag));
    };
    for (size_t idx = 0; idx < prev.size(); idx++) {
      const Key& k = prev.keys[idx];
      ll d = prev.price[idx];
      ll t = (ll)k.e - ri;
      uint32_t p = (uint32_t)idx;
      if (a[i] == 2) {
        if (k.c > 0) { Key k2 = k; k2.c--; emit(k2, t, d + ui * t, p, 255); }
        else {
          if (pairs_below < 0 || i < pairs_below) place(k, d, t, 1, 1, p, 0);
          place(k, d, t, 2, 4, p, 64);
        }
      } else place(k, d, t, a[i] / 5, k.c, p, 0);
    }
    // keep the K best by price + projection
    rank.clear();
    const ll* Pi = &PR[(size_t)i * EH];
    for (size_t idx = 0; idx < cur.size(); idx++)
      rank.push_back({cur.price[idx] + Pi[cur.keys[idx].e], (uint32_t)idx});
    if ((ll)rank.size() > K) {
      std::nth_element(rank.begin(), rank.begin() + K, rank.end());
      rank.resize(K);
    }
    std::sort(rank.begin(), rank.end());
    if (rank.empty()) fprintf(stderr, "empty at i=%ld a=%d prev=%zu e0=%d r=%lld\n", i, a[i], prev.size(), prev.size() ? prev.keys[0].e : -1, ri);
    CHECK(!rank.empty());
    Table nxt; nxt.reset(rank.size());
    par[i].resize(rank.size()); act[i].resize(rank.size());
    for (size_t j = 0; j < rank.size(); j++) {
      uint32_t idx = rank[j].second;
      nxt.insert_min(cur.keys[idx], cur.price[idx]);
      par[i][j] = cpar[idx]; act[i][j] = cact[idx];
    }
    peak = std::max<ll>(peak, cur.size());
    std::swap(prev, nxt);
  }
  // best terminal state
  size_t best = 0;
  for (size_t j = 1; j < prev.size(); j++) if (prev.price[j] < prev.price[best]) best = j;
  ll excess_cost = prev.price[best];
  std::vector<uint8_t> acts(n);
  uint32_t j = (uint32_t)best;
  for (long i = 0; i < n; i++) { acts[i] = act[i][j]; j = par[i][j]; }
  // replay actions from the high end
  std::vector<std::vector<long>> groups;
  std::vector<std::vector<int>> slots(NCNT + 1);
  int credit = 0; long prepaid = -1;
  for (long i = n - 1; i >= 0; i--) {
    uint8_t ac = acts[i];
    if (ac == 255) { CHECK(a[i] == 2 && credit > 0); groups[prepaid].push_back(i); credit--; continue; }
    int y = ac & 63; bool packet = ac & 64;
    int need = a[i] == 2 ? (packet ? 2 : 1) : a[i] / 5;
    long g;
    if (y == 0) { g = (long)groups.size(); groups.emplace_back(); y = RU; }
    else { CHECK(!slots[y].empty()); g = slots[y].back(); slots[y].pop_back(); }
    groups[g].push_back(i);
    CHECK(y >= need);
    if (y > need) slots[y - need].push_back((int)g);
    if (a[i] == 2) { prepaid = g; credit = packet ? 4 : 1; }
  }
  printf("[");
  for (size_t g = 0; g < groups.size(); g++) {
    printf("%s[", g ? "," : "");
    for (size_t q = 0; q < groups[g].size(); q++) printf("%s%ld", q ? "," : "", groups[g][q]);
    printf("]");
  }
  printf("]\n");
  struct rusage ru; getrusage(RUSAGE_SELF, &ru);
  fprintf(stderr, "BEAM n=%ld W=%lld L=%lld K=%lld E=%d groups=%zu excess_cost=%lld dropped=%lld peak_candidates=%lld cpu=%.2f rss_kib=%ld\n",
          n, W, L, K, E, groups.size(), excess_cost, dropped, peak, (double)clock() / CLOCKS_PER_SEC, ru.ru_maxrss);
  return 0;
}
