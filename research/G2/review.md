# G2 Review — Claim F15: Is Cost-Ranked Trim Optimal in R7?

- **Reviewer:** G2 (Antigravity / Gemini)
- **Claim under review (F15, `research/A1b/README.md` §What to fund next, item 2, tagged `[thm]`):**
  In R7's `trim`, keeping strictly the states with `cost < cut` (`cut` = $K$-th smallest cost) and pooling the rest is optimal for the final lower bound: no other selection rule at the same $K$ (e.g., ranking by an estimate of cost-to-go) can yield a larger final lower bound, because cost ranking maximizes the minimum discarded cost and the pooled state's capacity is maximal anyway.
- **Verdict:** **(b) Refuted as a theorem.** Concrete, hand-verifiable counterexamples exist at $H = C = 4$ (with $W = 100, L = 3$, canonical alphabet), **both** when multiple trims interact (even with no size-2 items, a single pool of fixed maximal capacity, no ties at `cut`, identical kept count $K - 1$, and literal exact cost-to-go ranking) **and** at a **single isolated trim** with exact 1-step continuation afterwards (via R7's per-credit pooling). Section 4 also states **(c)** the exact narrow theorem that A1b's argument *does* establish.

---

## 1. Why Claim F15 Fails — Three Independent Mechanisms

Every alternative kept/discarded partition `(kept, disc)` in `tools/r7/levels.cpp::trim` (pooled identically by credit `r` with `cheapest[r] = min cost` and `least[r] = min waste`) yields a **provably valid** global lower bound (`research/G1/review.md` §1.3(c)). A1b's optimality argument fails to establish maximality of the **final** bound for three distinct reasons:

1. **Downstream trim non-monotonicity / key coalescence (multi-trim, even with $r \equiv 0, w \equiv 0$):**
   Even on instances with no size-2 items (where $r = 0, w = 0$ everywhere, every trim creates a single pool of fixed maximal capacity $(s_m + 100e)/5$, and all costs at the trim are strictly distinct), R7's trimmed DP is **not monotone** in the kept states. Keeping a different state changes later layers and can cause its descendants to **deduplicate (coalesce)** with states arriving from another level, keeping a later layer size $\le K$ and **preventing a subsequent destructive trim**. Literal `cost + exact_cost_to_go` ranking beats cost-ranking via this mechanism (**Counterexample 1**).
2. **Per-credit pooling `cheapest[r]` (fails even at a single isolated trim):**
   `levels.cpp` lines 40–51 use one global threshold `cut` across all five credit classes $r \in \{0..4\}$, but pool discarded states **separately by credit `r`**, creating up to five pooled states `((q_r,), cheapest[r], least[r])`. Maximizing $\min_{r} \text{cheapest}[r]$ does **not** maximize each `cheapest[r]` individually. Discarding a cheap state in a credit class $r_a$ whose pooled continuation is still expensive (or unrelaxed) frees a kept slot for a costlier state in a bottleneck credit class $r_b$, raising `cheapest[r_b]` and strictly increasing the final bound even when **only one trim** occurs in the entire run (**Counterexample 2**).
3. **Waste-dependent pooled capacity `least[r]` (single credit class, variable waste):**
   A1b asserts that any alternative selection gives a pool with *"the same maximal capacity"*. In `levels.cpp` lines 45–50, `q_pool = (slack - 2*r - least[r]) / 5`, where `least[r]` is the minimum waste over **discarded** states in class $r$—not over all states. Whenever two states in the same credit class $r$ have wastes differing by a positive multiple of $5$ (requiring $\ge 10$ size-2 items, since $w \equiv s_m - 2r \pmod 5$), keeping the lower-waste state raises `least[r]` by $\ge 5$ and strictly **reduces** the pooled slot capacity by $\ge 1$ unit (5 lb), trading lower pooled cost against strictly tighter pooled capacity.

---

## 2. Concrete Counterexamples ($H = C = 4$, $W = 100$, $L = 3$)

All numbers below are **exact integers** `[exact]`, independently checked against compiled `tools/r7/levels.cpp` (assertions enabled) and both exact oracles in `tools/oracle/exact.py` (`solve` and `enumerate_optimum`) via `research/G2/verify_ce.py`.

### Counterexample 1 — Pure multiples of 5 ($r \equiv 0, w \equiv 0$), literal `cost + exact_ctg` ranking

- **Instance:** $n = 9$, $c = [60, 85, 75, 70, 90, 85, 75, 20, 35]$, $K = 2$, $H = C = 4$.
- **Exact OPT:** **58** (optimal partition `[[0, 8], [6, 7], [5], [4], [3], [2], [1]]`; volume LB = 50; untrimmed R7 at $K = 1000$ gives **58**).
- **Results at $K = 2$:**
  - **R7 cost-ranked (`levels.cpp`):** **53** (`base = 50`, `ans = 3`).
  - **Exact cost-to-go ranking (`cost + exact_ctg`, keeping $|A| = K - 1 = 1$):** **55** (`base = 50`, `ans = 5`) — **strictly larger than 53**, valid LB $\le 58$.

**Hand-verifiable trace (no size-2 items, so $r = 0, w = 0$ everywhere; slots in 5-lb units):**

Steps $i = 8 \dots 4$ have $\le 2$ states per level (no trims). After $i = 4$ (`slack = 95`, `base = 39`):
- $e = 0$: `({9,5,3,2}, cost=0)`, `({13,3,2,1}, cost=1)`
- $e = 1$: `({16,13,5,3,2}, cost=4)`

**Step $i = 3$** ($c_3 = 70, x_3 = 14$, `rise = 0`, `slack = 25`, `base = 39`):
Level $e = 1$ receives **3 states** ($3 > K = 2$) with **strictly distinct costs $\{1, 2, 5\}$** (no ties at `cut = 2`):
- $\sigma_1 = (\{9, 6, 5, 3, 2\},\; \text{cost}=1)$ — max slot $9 < 12$, so none of $x_2=15, x_1=17, x_0=12$ fits; exact cost-to-go $= 1 + 1 + 8 = 10 \implies \text{cost} + \text{ctg} = \mathbf{11}$.
- $\sigma_2 = (\{13, 6, 3, 2, 1\},\; \text{cost}=2)$ — slot $13$ absorbs $x_0 = 12$ at $i = 0$ (saving $u_0 = 4$); exact cost-to-go $= 1 + 1 + 4 = 6 \implies \text{cost} + \text{ctg} = \mathbf{8}$.
- $\sigma_3 = (\{13, 5, 3, 2, 2\},\; \text{cost}=5)$ — exact cost-to-go $= 6 \implies \text{cost} + \text{ctg} = \mathbf{11}$.
Level $e = 2$ has one state: `({16,13,6,5,3,2}, cost=6)`.

| Step | R7 Cost-Ranked (`cost < 2`) | `cost + exact_ctg` (keeps 1 state, same count) |
|---|---|---|
| **$i = 3, e = 1$ trim** | Keeps $\sigma_1$ (`cost=1`); pools $\{\sigma_2, \sigma_3\} \to (\{25\}, 2)$. | Keeps $\sigma_2$ (`cost=2`, lowest `cost+ctg=8`); pools $\{\sigma_1, \sigma_3\} \to (\{25\}, 1)$. *(Per-step pool is strictly cheaper: 1 vs 2, identical capacity 25!)* |
| **$i = 2$** ($x_2 = 15$, `rise=1`, `base=45`) | $e=0$: `({10}, 2)`. $e=1$ gets **3 states**: `({9,6,5,5,3,2}, 2)`, `({25,5}, 3)`, and `({13,6,5,3,2,1}, 7)` (from $e=2$ fitting $15$ in $16 \to 1$). **Trim triggers again ($3 > 2$):** keeps `({9,6,5,5,3,2}, 2)` and pools the other two into giant slot **`({30}, 3)`**. | $e=0$: `({10}, 1)`. $e=1$: $\sigma_2$ opens to `({13,6,5,3,2,1}, 3)`, which **coalesces** with `({13,6,5,3,2,1}, 7)` from $e=2$! Only **2 states** at $e=1$: `({25,5}, 2)` and `({13,6,5,3,2,1}, 3)`. **No trim triggers ($2 \le 2$)!** |
| **$i = 1$** ($x_1 = 17$, `rise=1`, `base=50`) | $e=0$: `({10,3}, 2)` and **`({13}, 3)`** (from `({30}, 3)` fitting $17$ into $30 \to 13$). | $e=0$: `({10,3}, 1)` and **`({8,5}, 2)`** (from `({25,5}, 2)` fitting $17$ into $25 \to 8$). |
| **$i = 0$** ($x_0 = 12$, `rise=0`, `u=4`) | `({13}, 3)` fits $12$ into slot $13$ at **0 extra cost** $\implies e=0$: `({1}, 3)`. **Bound = $50 + 3 = \mathbf{53}$.** | Neither `({10,3}, 1)` nor `({8,5}, 2)` has a slot $\ge 12$; every $e=0$ state opens (+4) $\implies \min = 1 + 4 = 5$ at $e=1$. **Bound = $50 + 5 = \mathbf{55}$.** |

*(Note: at $i = 0$, `ctg = 0` so `cost + exact_ctg` coincides with R7 cost-ranking; the two runs differ at the single trim $(i = 3, e = 1)$ only.)*

### Counterexample 1b — Minimal 7-item pure multiples-of-5 instance

- **Instance:** $n = 7$, $c = [65, 60, 95, 35, 65, 5, 60]$, $K = 2$, $H = C = 4$, **OPT = 33** (`base = 29`).
- At $i = 2, e = 0$, three states have distinct costs $\{0, 1, 3\}$: `({7,1}, 0)`, `({6,1,1}, 1)`, `({8}, 3)`.
- **R7 cost-ranked** keeps `({7,1}, 0)` and pools to `({8}, 1)` (2 distinct states), triggering a second trim at $i = 1, e = 0$ that creates `({16}, 1)` which absorbs $x_0 = 13$ for free $\implies$ **30**.
- **Keeping `({8}, 3)`** (fewest slots, $|A| = 1 = K - 1$)—or even keeping $A = \emptyset$ at $i = 2$—collapses $e = 0$ to the single distinct key `({8}, 0)`, so $i = 1, e = 0$ has only 2 states (`({8,8}, 0)` and `({8,6,1,1}, 3)`), **no trim triggers at $i = 1$**, and $x_0 = 13$ forces an opening (+4) $\implies$ **33 = OPT > 30**.

### Counterexample 2 — Single isolated trim with size-2 items (per-credit pooling)

- **Instance:** $n = 6$, $c = [60, 80, 90, 2, 65, 2]$, $K = 4$, $H = C = 4$.
- **Exact OPT:** **24** (optimal partition `[[3, 4, 5], [2], [1], [0]]`; `base = 20`; untrimmed R7 = **24**).
- **Only ONE trim occurs in the entire run** (at $i = 1, e = 0$, with literally one item $c_0 = 60, x_0 = 12$ remaining, `rise = 0`, `u = 4`, exact 1-step continuation afterwards).

Before trim at $i = 1, e = 0$ (`layer_slack = 61`, 5 states $> K = 4$):

| # | State `(r, slots, cost, waste)` | Pooled slot of its credit class `r` | Exact 1-step cost at $i = 0$ ($x_0 = 12, u_0 = 4$) |
|---:|---|---:|---:|
| 0 | `(r=0, (6, 4, 2), cost=0, w=1)` | $q_0 = (61 - 0 - 1)/5 = \mathbf{12}$ | $0 + 4 = 4$ *(pool absorbs 12 for 0!)* |
| 1 | `(r=3, (5, 4, 2), cost=0, w=0)` | $q_3 = (61 - 6 - 0)/5 = \mathbf{11}$ | $0 + 4 = 4$ *(pool still $< 12$, pays +4!)* |
| 2 | `(r=0, (7, 4, 1), cost=2, w=1)` | $q_0 = \mathbf{12}$ | $2 + 4 = 6$ |
| 3 | `(r=3, (7, 4), cost=2, w=0)` | $q_3 = \mathbf{11}$ | $2 + 4 = 6$ |
| 4 | `(r=0, (7, 3, 2), cost=3, w=1)` | $q_0 = \mathbf{12}$ | $3 + 4 = 7$ |

- **R7 cost-ranked (`cut = 2`, keeps strict `< 2`, i.e., $|A^*| = 2$ states `{0, 1}`):**
  Pools `{2, 4}` into `P_0 = (r=0, (12,), cost=2, w=1)` and `{3}` into `P_3 = (r=3, (11,), cost=2, w=0)`.
  At $i = 0$, `P_0` exact-fills $x_0 = 12$ at cost **2** $\implies$ **Bound = $20 + 2 = \mathbf{22}$**.
- **Alternative selection (keeps same count $|A| = 2 < K - 1$: `{0, 2}`, both in $r = 0$):**
  Pools `{1, 3}` into `P_3 = (r=3, (11,), cost=0, w=0)` (harmless: slot $11 < 12$, still pays $0 + 4 = 4$ at $i = 0$) and `{4}` into `P_0 = (r=0, (12,), cost=3, w=1)` (exact-fills $12$ at cost **3**).
  At $i = 0$, $\min = \min(4, 6, 4, 3) = \mathbf{3}$ $\implies$ **Bound = $20 + 3 = \mathbf{23} > \mathbf{22}$** (valid LB $\le 24$).

---

## 3. Verification Record

- **Script:** `research/G2/verify_ce.py` (compiles unmodified `tools/r7/levels.cpp` with `clang++ -O3 -std=c++17`, asserts exact agreement on all R7 baselines and against both `tools/oracle/exact.py::solve` and `enumerate_optimum`, and enforces $|A| \le |A^*| \le K - 1$).
- **Command:** `compute/run.sh . /tmp/g2-verify 'clang++ -O3 -std=c++17 tools/r7/levels.cpp -o /tmp/levels && python3 research/G2/verify_ce.py /tmp/levels'`
- **Resources:** `< 1 s` wall (`wall_s=0`), `< 0.02` CPU-min in Docker (`santa-research-compute:1`), plus ~25 s host Python for the counterexample search. Total compute well under the 2 CPU-min budget.
- **Output:** All 3 cases (`CE1`, `CE1b`, `CE2`) **PASS** with 0 assertion failures.

---

## 4. What A1b's Argument *Does* Establish (Part c)

Fix a single trim on a state set $S$ ($|S| > K$) at step $m$, level $e$, where any rule keeps $A \subsetneq S$ with $|A| \le K - 1$ and pools $D = S \setminus A$:

1. **Per-step global minimum discarded cost:** Let $c_{(K)}$ be the $K$-th smallest cost in $S$ and $A^* = \{\sigma \in S : c(\sigma) < c_{(K)}\}$. By pigeonhole, any $A$ with $|A| \le K - 1$ leaves at least one of the $K$ cheapest states in $D$, so $\min_{\sigma \in D} c(\sigma) \le c_{(K)} = \min_{\sigma \in S \setminus A^*} c(\sigma)$. *(This bounds the global minimum across all credits, not each `cheapest[r]` individually.)*
2. **Final-bound optimality in the restricted single-trim, single-pool regime:** Suppose **all four** of the following hold:
   - (i) **No subsequent trims** occur downstream, and the downstream continuation value $V_m$ is monotone under slot-embedding (in particular, $V_m(P) \le V_m(\sigma)$ for all $\sigma \in S$, which holds for the exact reservation game from $m$ to $0$);
   - (ii) **Single credit class** $r$ across $S$ (one pooled state $P$);
   - (iii) **Uniform waste** $w$ across $S$ (so $P$'s capacity $(s_m + 100e - 2r - w)/5$ is independent of $D$);
   - (iv) $|A| \le K - 1$.

   Then for every such $A$, letting $c_D = \min_{\sigma \in S \setminus A} c(\sigma) \le c_{(K)} = c_{D^*}$:
   - $c_D + V_m(P) \le c_{D^*} + V_m(P)$; and
   - for every $\sigma \in A^*$, either $\sigma \in A$ (so $\Phi(A) \le c(\sigma) + V_m(\sigma)$) or $\sigma \in S \setminus A$ (so $\Phi(A) \le c_D + V_m(P) \le c(\sigma) + V_m(\sigma)$ since $c_D \le c(\sigma)$ and $V_m(P) \le V_m(\sigma)$).

   Hence $\Phi(A) = \min\big(\min_{\sigma \in A}(c(\sigma) + V_m(\sigma)),\; c_D + V_m(P)\big) \le \Phi(A^*)$.

All three structural hypotheses (i)–(iii) are violated in general R7 runs, and Counterexamples 1 and 2 prove that dropping either (i) or (ii) already breaks final-bound optimality.

---

## 5. Implications for Project State

- **Retract `[thm]` on F15** in `research/A1b/README.md`, `BLACKBOARD.md`, and `GRAVEYARD.md` (G10). Cost-ranking is **not** provably optimal for the final R7 bound at fixed $K$.
- **Practical nuance:** Refuting F15 as a theorem does *not* automatically imply that a cheap cost-to-go heuristic will beat $4\times K$ at equal CPU on the 300k instance—CE1's gain comes from downstream coalescence/trim-avoidance and CE2's from credit-class imbalance, neither of which a naive single-step score captures cleanly. Downgrading G10 from `[thm]` to an unprioritised conjecture (while noting that credit-aware or coalescence-aware selection is not mathematically ruled out) accurately reflects what is established.
