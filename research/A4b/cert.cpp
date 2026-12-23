// A4b: A4 clean-room implementation generalised to capacity W (multiple of 5,
// 10..120) and loading L >= 0 (terminal weight L+1), per research/A2g/general.md.
// Original header: A4 clean-room implementation of the two-ceiling last-return lower bound
// specified in research/A2e/certificate.md (sections 1-5).  Written from the
// specification text only; no A2/A2b/A2e source was consulted.
//
// Input (text): n, n sizes, m, m group maxima of the incumbent U.
// Output: min_delta = min{J_0+1, M}; F(P) >= F(U) + min_delta for every
// feasible P, provided dropped_E == dropped_big == 0.
//
// Build: clang++ -std=c++17 -O3 -Wall -Wextra cert.cpp -o cert
#include <algorithm>
#include <cassert>
#include <chrono>
#include <cinttypes>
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

// ---------------------------------------------------------------- parameters
struct Params {
  ll A = 36, cbase = 18, ccap = 80, cdiv = 5, W = 100, L = 3;
  int D = 23, E = 14, gper = 8;
  std::vector<std::pair<ll, ll>> Ksched;  // (K, threshold): K applies for i >= threshold
  bool dominance = true, exactfill = true;
  std::string input, ckpt, csv;
  double cpu_limit = 1e18, wall_limit = 250;
  long stop_at = -1;  // stop (and checkpoint) once the table at this cut is built
  int trace = 0;
  long every = 0;       // also write block rows every this many cuts
  std::string blocks;   // file for those rows
};

static ll Kof(const Params& P, long i) {
  for (auto& kt : P.Ksched)
    if (i >= kt.second) return kt.first;
  return P.Ksched.back().first;
}

struct Counters {
  ll retained = 0, peak = 0, peak_cut = -1, cutoffs = 0, merges = 0, droppedE = 0,
     droppedBig = 0, domskip = 0, seeds = 0, expanded = 0;
};

static long maxrss_kib() {
  struct rusage ru;
  getrusage(RUSAGE_SELF, &ru);
  return ru.ru_maxrss;  // KiB on Linux
}
static double cpu_now() { return (double)clock() / CLOCKS_PER_SEC; }

static uint64_t fnv(const void* p, size_t len, uint64_t h) {
  const unsigned char* q = (const unsigned char*)p;
  for (size_t i = 0; i < len; i++) h = (h ^ q[i]) * 0x100000001B3ULL;
  return h;
}

int main(int argc, char** argv) {
  Params P;
  std::string ks = "20000@16000,200000@1173,1000000@0";
  for (int a = 1; a < argc; a++) {
    std::string s = argv[a];
    auto nxt = [&]() -> std::string {
      CHECK(a + 1 < argc);
      return argv[++a];
    };
    if (s == "--input") P.input = nxt();
    else if (s == "--A") P.A = atoll(nxt().c_str());
    else if (s == "--W") P.W = atoll(nxt().c_str());
    else if (s == "--L") P.L = atoll(nxt().c_str());
    else if (s == "--cbase") P.cbase = atoll(nxt().c_str());
    else if (s == "--ccap") P.ccap = atoll(nxt().c_str());
    else if (s == "--cdiv") P.cdiv = atoll(nxt().c_str());
    else if (s == "--D") P.D = atoi(nxt().c_str());
    else if (s == "--E") P.E = atoi(nxt().c_str());
    else if (s == "--gper") P.gper = atoi(nxt().c_str());
    else if (s == "--K") ks = nxt();
    else if (s == "--nodom") P.dominance = false;
    else if (s == "--noexact") P.exactfill = false;
    else if (s == "--ckpt") P.ckpt = nxt();
    else if (s == "--csv") P.csv = nxt();
    else if (s == "--cpu-limit") P.cpu_limit = atof(nxt().c_str());
    else if (s == "--wall-limit") P.wall_limit = atof(nxt().c_str());
    else if (s == "--stop-at") P.stop_at = atol(nxt().c_str());
    else if (s == "--trace") P.trace = atoi(nxt().c_str());
    else if (s == "--every") P.every = atol(nxt().c_str());
    else if (s == "--blocks") P.blocks = nxt();
    else {
      fprintf(stderr, "unknown argument %s\n", s.c_str());
      return 2;
    }
  }
  {  // K schedule "K@thr,K@thr,..." in decreasing threshold order
    size_t p = 0;
    while (p < ks.size()) {
      size_t q = ks.find(',', p);
      if (q == std::string::npos) q = ks.size();
      std::string item = ks.substr(p, q - p);
      size_t at = item.find('@');
      ll K = atoll(item.substr(0, at).c_str());
      ll thr = at == std::string::npos ? 0 : atoll(item.substr(at + 1).c_str());
      P.Ksched.push_back({K, thr});
      p = q + 1;
    }
    CHECK(!P.Ksched.empty());
    for (size_t j = 1; j < P.Ksched.size(); j++) CHECK(P.Ksched[j].second < P.Ksched[j - 1].second);
    CHECK(P.Ksched.back().second == 0);
  }
  CHECK(P.D >= 2 && P.E >= 0 && P.E <= 250 && P.gper >= 1 && P.cdiv >= 1 && P.A >= 0);
  CHECK(P.W % 5 == 0 && P.W >= 10 && P.W <= 5 * NCNT && P.L >= 0 && P.L <= 1000000);
  const ll W = P.W, RU = P.W / 5;  // capacity and room units per group

  // ------------------------------------------------------------ input
  FILE* fin = P.input.empty() ? stdin : fopen(P.input.c_str(), "r");
  CHECK(fin);
  long n, m;
  CHECK(fscanf(fin, "%ld", &n) == 1 && n >= 1);
  std::vector<int> a(n);
  for (long i = 0; i < n; i++) {
    CHECK(fscanf(fin, "%d", &a[i]) == 1);
    CHECK(a[i] == 2 || (a[i] >= 5 && a[i] <= W && a[i] % 5 == 0));
  }
  CHECK(fscanf(fin, "%ld", &m) == 1 && m >= 1);
  std::vector<long> mx(m);
  for (long j = 0; j < m; j++) CHECK(fscanf(fin, "%ld", &mx[j]) == 1 && mx[j] >= 0 && mx[j] < n);
  if (fin != stdin) fclose(fin);

  // ------------------------------------------------------------ cut data (section 1)
  std::vector<ll> S(n + 1, 0), V(n + 1, 0), s(n + 1, 0), r(n + 1, 0), Bu(n + 1, 0), b(n + 1, 0);
  for (long i = n - 1; i >= 0; i--) S[i] = S[i + 1] + a[i];
  for (long i = 0; i <= n; i++) {
    V[i] = (S[i] + W - 1) / W;
    s[i] = W * V[i] - S[i];
  }
  for (long i = 0; i < n; i++) r[i] = V[i] - V[i + 1];
  for (long j = 0; j < m; j++) Bu[mx[j]]++;
  for (long i = n - 1; i >= 0; i--) Bu[i] += Bu[i + 1];
  ll FU = 0;
  for (long j = 0; j < m; j++) FU += P.L + 1 + mx[j];
  ll FU2 = 0, maxb = 0;
  for (long i = 0; i <= n; i++) {
    b[i] = Bu[i] - V[i];
    if (i < n) FU2 += (i == 0 ? P.L + 1 : 1) * Bu[i];
    CHECK(b[i] >= 0);  // U must be at least as large as the volume bound
    maxb = std::max(maxb, b[i]);
    if (i < n) CHECK(s[i] >= 0 && s[i] < W && (r[i] == 0 || r[i] == 1));
  }
  CHECK(FU == FU2);
  auto u = [&](long i) -> ll { return i == 0 ? P.L + 1 : 1; };
  auto g = [&](long i) -> ll { return (i % P.gper) == 0 ? 1 : 0; };

  // ------------------------------------------------------------ ceilings (section 3)
  std::vector<ll> C(n + 1, 0);
  {
    ll p = 0;
    C[0] = 0;
    for (long i = 0; i < n; i++) {
      p = std::max<ll>(0, p + 4 * b[i] - 1);
      C[i + 1] = std::max(P.A, std::min(P.ccap, P.cbase + p / P.cdiv));
    }
    for (long i = 0; i < n; i++) CHECK(C[i] <= C[i + 1] + 1);
  }
  const int EH = P.E + 2;  // lookahead arguments 0..E+1
  std::vector<ll> H((size_t)(n + 1) * EH), F((size_t)(n + 1) * EH);
  for (int e = 0; e < EH; e++) {
    H[e] = P.A;
    F[e] = 0;
  }
  for (long i = 1; i <= n; i++) {
    long j = i - 1;
    for (int e = 0; e < EH; e++) {
      ll t = std::max<ll>(0, e - r[j]);
      ll tp = std::max<ll>(t, s[j] == 0 ? 1 : 0);
      CHECK(tp < EH);
      H[(size_t)i * EH + e] = std::max(P.A - C[i], u(j) * (t - b[j]) + H[(size_t)j * EH + t]);
      F[(size_t)i * EH + e] = std::max<ll>(0, u(j) * (tp - b[j]) - g(j) + F[(size_t)j * EH + tp]);
    }
    for (int e = 1; e < EH; e++) {  // monotonicity required by the proof
      CHECK(H[(size_t)i * EH + e] >= H[(size_t)i * EH + e - 1]);
      CHECK(F[(size_t)i * EH + e] >= F[(size_t)i * EH + e - 1]);
    }
  }

  uint64_t fp = 0xCBF29CE484222325ULL;
  fp = fnv(a.data(), a.size() * sizeof(int), fp);
  fp = fnv(mx.data(), mx.size() * sizeof(long), fp);
  {
    ll pv[10] = {P.A, P.cbase, P.ccap, P.cdiv, P.D, P.E, P.gper, (ll)P.dominance * 2 + P.exactfill, P.W, P.L};
    fp = fnv(pv, sizeof pv, fp);
    for (auto& kt : P.Ksched) fp = fnv(&kt, sizeof kt, fp);
  }

  // ------------------------------------------------------------ frontier
  const int DOMMAX = (int)std::min<ll>(RU - 1, NCNT - 1);  // dominance tests room sums <= this
  Table prev, cur;
  Counters ct;
  long cut;  // the table in prev is the table at this cut
  ll Jprev;  // J at that cut
  bool resumed = false;
  if (!P.ckpt.empty()) {
    FILE* fc = fopen(P.ckpt.c_str(), "rb");
    if (fc) {
      uint64_t fp2;
      size_t sz;
      CHECK(fread(&fp2, 8, 1, fc) == 1);
      CHECK(fp2 == fp);
      CHECK(fread(&cut, sizeof cut, 1, fc) == 1);
      CHECK(fread(&Jprev, sizeof Jprev, 1, fc) == 1);
      CHECK(fread(&ct, sizeof ct, 1, fc) == 1);
      CHECK(fread(&sz, sizeof sz, 1, fc) == 1);
      prev.keys.resize(sz);
      prev.price.resize(sz);
      CHECK(fread(prev.keys.data(), sizeof(Key), sz, fc) == sz);
      CHECK(fread(prev.price.data(), sizeof(ll), sz, fc) == sz);
      fclose(fc);
      prev.rebuild_index();
      resumed = true;
      fprintf(stderr, "resumed at cut %ld with %zu states, J=%lld\n", cut, sz, Jprev);
    }
  }
  if (!resumed) {
    prev.reset(16);
    Key k0;
    memset(&k0, 0, sizeof k0);
    prev.insert_min(k0, 0);
    cut = n;
    Jprev = C[n];
  }

  FILE* fcsv = nullptr;
  if (!P.csv.empty()) {
    bool exists = false;
    if (FILE* t = fopen(P.csv.c_str(), "r")) {
      exists = true;
      fclose(t);
    }
    fcsv = fopen(P.csv.c_str(), "a");
    CHECK(fcsv);
    if (!exists)
      fprintf(fcsv,
              "lo,hi,cpu_s,retained,peak,peak_cut,cutoffs,merges,dropped_E,dropped_big,domskip,seeds,"
              "J_lo,min_price_lo,states_lo\n");
  }
  Counters blk0 = ct;
  long hi = cut;
  double t0 = cpu_now();
  auto wall0 = std::chrono::steady_clock::now();
  std::vector<ll> scores;
  FILE* fblk = nullptr;
  ll bk_rows = 0, bk_peak = -1, bk_at = -1, bk_merges = ct.merges;
  if (P.every > 0) {
    CHECK(!P.blocks.empty() && cut % P.every == 0);
    bool exists = false;
    if (FILE* t = fopen(P.blocks.c_str(), "r")) {
      exists = true;
      fclose(t);
    }
    fblk = fopen(P.blocks.c_str(), "a");
    CHECK(fblk);
    if (!exists) fprintf(fblk, "hi,lo,min_delta,rows,peak,at,merges,dropped,ceiling,cuts,states\n");
  }
  std::vector<uint8_t> keep;

  while (cut > 0) {
    if (cpu_now() - t0 > P.cpu_limit) break;
    if (std::chrono::duration<double>(std::chrono::steady_clock::now() - wall0).count() > P.wall_limit) break;
    if (P.stop_at >= 0 && cut <= P.stop_at) break;
    const long i = cut - 1;  // process item i: cut i+1 -> cut i
    const ll ui = u(i), bi = b[i], ri = r[i], si = s[i];
    const ll* Hi = &H[(size_t)i * EH];
    const ll* Fi = &F[(size_t)i * EH];
    const int ai = a[i];
    cur.reset(prev.size() * 2 + 64);

    auto emit = [&](Key& k, ll e2, ll d2, bool merged) {
      if (e2 > P.E) {
        CHECK(e2 == P.E + 1);
        if (d2 + Hi[e2] <= P.A) ct.droppedE++;
        return;
      }
      if (d2 + Hi[e2] > P.A) return;  // h test
      k.e = (uint8_t)e2;
      CHECK(W * e2 + si - 5 * (ll)k.sum - 2 * (ll)k.c >= 0);  // identity (1), w >= 0
      if (merged) ct.merges++;
      cur.insert_min(k, d2);
    };

    // place x room units with new credit c2 (exact fill, any larger room, or open)
    auto place = [&](const Key& k, ll d, ll t, int x, int c2) {
      if (t >= 0) {
        if (P.exactfill && has_room(k, x)) {
          Key k2 = k;
          k2.c = (uint8_t)c2;
          remove_room(k2, x);
          emit(k2, t, d + ui * (t - bi), false);
          return;
        }
        for (int y = x; y < NCNT; y++) {
          if (!k.cnt[y]) continue;
          if (y == x && P.exactfill) continue;
          Key k2 = k;
          k2.c = (uint8_t)c2;
          remove_room(k2, y);
          add_room(k2, y - x);
          emit(k2, t, d + ui * (t - bi), false);
        }
        for (int j = 0; j < NBIG; j++) {
          int y = k.big[j];
          if (!y || y < x || (j > 0 && k.big[j - 1] == y)) continue;
          if (y == x && P.exactfill) continue;
          Key k2 = k;
          k2.c = (uint8_t)c2;
          remove_room(k2, y);
          if (!add_room(k2, y - x)) {
            ct.droppedBig++;
            continue;
          }
          emit(k2, t, d + ui * (t - bi), false);
        }
      } else {
        CHECK(t == -1 && k.sum < x);  // by (1) nothing fits
      }
      // open a new group at index i
      Key k2 = k;
      k2.c = (uint8_t)c2;
      bool merged = false;
      int room = (int)RU - x;
      if (room > 0) {
        if (nrooms(k2) >= P.D) {
          CHECK(nrooms(k2) == P.D);
          int y1, y2;
          two_smallest(k2, y1, y2);
          remove_room(k2, y1);
          remove_room(k2, y2);
          if (!add_room(k2, y1 + y2)) {
            ct.droppedBig++;
            return;
          }
          merged = true;
        }
        if (!add_room(k2, room)) {
          ct.droppedBig++;
          return;
        }
      }
      emit(k2, t + 1, d + ui * (t + 1 - bi), merged);
    };

    // ---- expansion of the retained keys
    const size_t np = prev.size();
    for (size_t idx = 0; idx < np; idx++) {
      const Key& k = prev.keys[idx];
      const ll d = prev.price[idx];
      if (P.dominance) {  // skip if a stored key merging two rooms (sum <= DOMMAX) is no dearer
        bool dom = false;
        for (int y1 = 1; 2 * y1 <= DOMMAX && !dom; y1++) {
          if (!k.cnt[y1]) continue;
          for (int y2 = y1; y1 + y2 <= DOMMAX; y2++) {
            if (k.cnt[y2] < (y1 == y2 ? 2 : 1)) continue;
            Key k2 = k;
            k2.cnt[y1]--;
            k2.cnt[y2]--;
            k2.cnt[y1 + y2]++;
            long f = prev.find(k2);
            if (f >= 0 && prev.price[f] <= d) {
              dom = true;
              break;
            }
          }
        }
        if (dom) {
          ct.domskip++;
          continue;
        }
      }
      ct.expanded++;
      const ll t = (ll)k.e - ri;
      if (t >= 0 && d + ui * (t - bi) + Hi[t] > P.A) continue;  // even the cheapest move fails
      if (ai == 2) {
        if (k.c > 0) {
          CHECK(t >= 0);
          Key k2 = k;
          k2.c--;
          emit(k2, t, d + ui * (t - bi), false);
        } else {
          place(k, d, t, 1, 1);  // pair reservation (size 5), one more two covered
          place(k, d, t, 2, 4);  // packet of five (size 10), four more covered
        }
      } else {
        place(k, d, t, ai / 5, k.c);
      }
    }

    // ---- return seeds (section 4)
    {
      ll emax = bi - 1;
      if (C[i] > C[i + 1] || g(i) == 1) emax = bi;
      for (ll e = 0; e <= emax; e++) {
        ll q = ui * (e - bi);
        if (e > P.E) {
          ct.droppedE++;
          continue;
        }
        for (int c = 0; c <= 4; c++) {
          ll T = W * e + si - 2 * c;
          if (T >= 0 && T % 5 == 0) {  // clean seed
            Key k;
            memset(&k, 0, sizeof k);
            k.c = (uint8_t)c;
            if (!add_room(k, (int)(T / 5))) CHECK(false);
            ll pr = C[i + 1] + 1 + q;
            if (pr + Hi[e] <= P.A) {
              k.e = (uint8_t)e;
              cur.insert_min(k, pr);
              ct.seeds++;
            }
          }
          if (T > 0) {  // paid seed
            Key k;
            memset(&k, 0, sizeof k);
            k.c = (uint8_t)c;
            if (!add_room(k, (int)((T - 1) / 5))) CHECK(false);
            ll pr = Jprev + 1 + q;
            if (pr + Hi[e] <= P.A) {
              k.e = (uint8_t)e;
              cur.insert_min(k, pr);
              ct.seeds++;
            }
          }
        }
      }
    }

    // ---- paid ceiling and paid test
    const ll Jhat = std::min(C[i], Jprev + g(i));
    const size_t nc = cur.size();
    keep.assign(nc, 1);
    scores.clear();
    for (size_t idx = 0; idx < nc; idx++) {
      const Key& k = cur.keys[idx];
      ll w = W * (ll)k.e + si - 5 * (ll)k.sum - 2 * (ll)k.c;
      if (w > 0) {
        ll sc = cur.price[idx] + Fi[k.e];
        if (sc <= Jhat) scores.push_back(sc);
      }
    }
    ll K = Kof(P, i), J = Jhat;
    if ((ll)scores.size() > K) {
      std::nth_element(scores.begin(), scores.begin() + K, scores.end());
      J = scores[K] - 1;
      ct.cutoffs++;
    }
    size_t out = 0;
    for (size_t idx = 0; idx < nc; idx++) {
      const Key& k = cur.keys[idx];
      ll w = W * (ll)k.e + si - 5 * (ll)k.sum - 2 * (ll)k.c;
      if (w > 0 && cur.price[idx] + Fi[k.e] > J) continue;
      cur.keys[out] = cur.keys[idx];
      cur.price[out] = cur.price[idx];
      out++;
    }
    cur.keys.resize(out);
    cur.price.resize(out);
    cur.rebuild_index();

    std::swap(prev, cur);
    cut = i;
    Jprev = J;
    ct.retained += (ll)out;
    if ((ll)out > ct.peak) {
      ct.peak = out;
      ct.peak_cut = i;
    }
    if (P.every > 0 && fblk) {
      bk_rows += (ll)out;
      if ((ll)out > bk_peak) {
        bk_peak = out;
        bk_at = i;
      }
      if (i % P.every == 0) {
        ll mn = INF;
        for (ll pr : prev.price) mn = std::min(mn, pr);
        fprintf(fblk, "%ld,%ld,%lld,%lld,%lld,%lld,%lld,%lld,%lld,%lld,%lld\n", i + P.every, i,
                std::min(J + 1, mn), bk_rows, bk_peak, bk_at, ct.merges - bk_merges, ct.droppedE + ct.droppedBig, J,
                ct.cutoffs, (ll)out);
        bk_rows = 0;
        bk_peak = -1;
        bk_at = -1;
        bk_merges = ct.merges;
      }
    }
    if (P.trace) {
      ll mn = INF;
      for (ll pr : prev.price) mn = std::min(mn, pr);
      fprintf(stderr, "cut %ld a=%d b=%lld C=%lld J=%lld states=%zu min=%lld\n", i, ai, bi, C[i], J, out,
              mn == INF ? 0 : mn);
    }
  }

  if (fblk) fclose(fblk);
  ll M = INF;
  for (ll pr : prev.price) M = std::min(M, pr);
  double cpu = cpu_now() - t0;
  double wall = std::chrono::duration<double>(std::chrono::steady_clock::now() - wall0).count();
  if (fcsv) {
    fprintf(fcsv, "%ld,%ld,%.2f,%lld,%lld,%lld,%lld,%lld,%lld,%lld,%lld,%lld,%lld,%lld,%zu\n", cut, hi, cpu,
            ct.retained - blk0.retained, ct.peak, ct.peak_cut, ct.cutoffs - blk0.cutoffs, ct.merges - blk0.merges,
            ct.droppedE - blk0.droppedE, ct.droppedBig - blk0.droppedBig, ct.domskip - blk0.domskip,
            ct.seeds - blk0.seeds, Jprev, M == INF ? (ll)0 : M, prev.size());
    fclose(fcsv);
  }
  if (cut > 0) {
    if (!P.ckpt.empty()) {
      std::string tmp = P.ckpt + ".tmp";
      FILE* fc = fopen(tmp.c_str(), "wb");
      CHECK(fc);
      size_t sz = prev.size();
      CHECK(fwrite(&fp, 8, 1, fc) == 1);
      CHECK(fwrite(&cut, sizeof cut, 1, fc) == 1);
      CHECK(fwrite(&Jprev, sizeof Jprev, 1, fc) == 1);
      CHECK(fwrite(&ct, sizeof ct, 1, fc) == 1);
      CHECK(fwrite(&sz, sizeof sz, 1, fc) == 1);
      CHECK(fwrite(prev.keys.data(), sizeof(Key), sz, fc) == sz);
      CHECK(fwrite(prev.price.data(), sizeof(ll), sz, fc) == sz);
      CHECK(fclose(fc) == 0);
      CHECK(rename(tmp.c_str(), P.ckpt.c_str()) == 0);
    }
    printf("CHECKPOINT cut=%ld J=%lld states=%zu min_price=%lld retained=%lld peak=%lld@%lld cutoffs=%lld "
           "merges=%lld dropped_E=%lld dropped_big=%lld cpu=%.2f wall=%.2f rss_kib=%ld\n",
           cut, Jprev, prev.size(), M == INF ? (ll)0 : M, ct.retained, ct.peak, ct.peak_cut, ct.cutoffs, ct.merges,
           ct.droppedE, ct.droppedBig, cpu, wall, maxrss_kib());
    return 3;
  }
  ll res = std::min(Jprev + 1, M);
  printf("RESULT min_delta=%lld J0=%lld M=%s FU=%lld LB=%lld n=%ld maxb=%lld retained=%lld peak=%lld@%lld "
         "cutoffs=%lld merges=%lld dropped_E=%lld dropped_big=%lld domskip=%lld expanded=%lld seeds=%lld "
         "cpu=%.2f wall=%.2f rss_kib=%ld\n",
         res, Jprev, M == INF ? "inf" : std::to_string(M).c_str(), FU, FU + res, n, maxb, ct.retained, ct.peak,
         ct.peak_cut, ct.cutoffs, ct.merges, ct.droppedE, ct.droppedBig, ct.domskip, ct.expanded, ct.seeds, cpu,
         wall, maxrss_kib());
  return 0;
}
