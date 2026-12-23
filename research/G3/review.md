# G3 Independent Proof & Implementation Review of Claim H9 (A2e Two-Ceiling Last-Return Optimality)

- **Reviewer:** G3 (Antigravity / Gemini, independent third-family review; no other reviewer's output consulted)
- **Reviewed branch / commit:** `g3-review` at `1598dfc09ead530e968b7fd33ed420cbc200856d`
- **Claim reviewed (H9):** `research/A2e/proof.md` and `research/A2e/` (`relax.sh`, `split.py`, `grid.py`, `road.cpp`, `seed.h`, `research/A2b/residual.h`) prove that every feasible partition of the canonical 300,000-item instance costs at least $F(U) + \min(J_0 + 1, \min \text{stored final price})$, and `experiments/E-A2e/split20000.csv` yields $0$, certifying that `data/ub_a2b.json` ($10{,}245{,}623{,}436$, 68,247 groups) is globally optimal.
- **Verdict:** **ACCEPT-WITH-CONDITIONS**
  - **Mathematical proof (`proof.md`):** **ACCEPT** — sound and complete; no logical gap or counterexample found.
  - **Implementation (`road.cpp`, `seed.h`, `residual.h`, `relax.sh`, `split.py`, `grid.py`):** **ACCEPT** — faithful to the proof; no soundness bug, overflow, bit-encoding error, or checkpoint bug found.
  - **Promotion condition for Claim H9 (global optimality = 10,245,623,436):** **One operational condition remains** per `start_here.md` §5: an independent end-to-end 300,000-item fresh replay via `sh research/A2e/replay.sh "$d"` from the empty suffix through `lo = 0` on the pinned tree, confirming `compare.py` matches `experiments/E-A2e/split20000.csv` (`dropped_D = dropped_E = 0`, `J_0 = 0`, `min_delta = 0`). Within G3's 15 CPU-min container budget, this review replayed the first 10,000 steps `[290000, 300000)` fresh from empty (exact match on all 12 non-timing columns), whereas the full replay (~13.2 CPU-min) is tracked separately as Lead replay; in addition, the author's archived run crossed a commit/script boundary at cut 212422 (`c8ea827` to final branch).

> **Note on the terminal formula wording in the review brief:** The assignment prompt summarizes the bound as $F(U) + \min(C_0 + 1, \min \text{stored final price})$. In two-ceiling (`-DSPLIT`) mode, the valid terminal fallback is **$J_0 + 1$**, not $C_0 + 1$, because $J_0 \le C_0 = 0$ and a paid path ending outside $J_0$ is only lower-bounded by $J_0 + 1$. Both `proof.md` (lines 419–420) and `road.cpp` (line 330, `best = second + 1`) use the correct $J_0 + 1$ formula. On `split20000.csv`, $J_0 = C_0 = 0$ and the stored terminal minimum is $0$, so both equal $0$.

---

## 1. Pinned Artifacts Audited

All digests verified on `1598dfc09ead530e968b7fd33ed420cbc200856d` (`shasum -a 256 -c experiments/E-A2e/SHA256SUMS` and independent `validation/check.py` and `research/A2e/audit.py` all pass):

| File | SHA-256 |
|---|---|
| `data/santas_list_capacities.json` | `1cd1b759724c427dc7e862612b41a649c463fb92ae15f810b9c856d7cc9f778f` |
| `data/ub_a2b.json` | `efd2339af17f74f3f326f7c6da53c34665ce0ec49683e6964cf617c331457ca4` |
| `research/A2e/proof.md` | `f5a998483cdf3734ef3d1016c961f386bcf24fc1ad41cbaeee42bd36f704e491` |
| `research/A2e/road.cpp` | `dfa5504c9e63a8ef3f928451baa4ee489ce8d6839cc2d7fc612371c693253c60` |
| `research/A2e/seed.h` | `6cc850b1c33f1718981bcc54acdec27dbf8d59474851ccd0bdb954e533ed4711` |
| `research/A2e/relax.sh` | `4ebac1a55636492375d503b31e6ee5dd04f51e5cceab8fce2046eb65d06a5f0c` |
| `research/A2e/split.py` | `559c5b422ae954fd17142c8d98b89a87f05cc64b6ea67605534bb38cb893af96` |
| `research/A2e/grid.py` | `bbde97f90e44aa989a960449588792b5f293eb1c34ce515f012af9b34da81273` |
| `research/A2b/residual.h` | `c4aa6f1e73040cd042f043ebac8c31df631eb5d8553b9f5746739812a915895f` |
| `experiments/E-A2e/split20000.csv` | `b740837e4a42e083fc0c04f099a2563796440cf4c084a403a127dd73ed1df60b` |

Independent `validation/check.py` confirms `data/ub_a2b.json` is a valid partition of $n = 300{,}000$ items ($W = 100$, $L = 3$, $\sum c_i = 6{,}824{,}638$, all $c_i \in \{2\} \cup \{5, 10, \dots, 100\}$) with 68,247 groups and exact cost $F(U) = 10{,}245{,}623{,}436$ (volume LB $10{,}245{,}575{,}846$, $b_0 = 0$, $\max_i b_i = 4$, $s_0 = 62$, 2,996 zero-slack cuts of which 1,775 have $b_i = 0$).

---

## 2. Adversarial Mathematical Audit of the Proof

We reconstruct and verify every link from `start_here.md` §2 to the final bound, addressing all seven mandated scrutiny points.

### 2.1 Objective identity and reservation conversion (`proof.md` §§ "Charges", "Reservation representation")

1. **Exact signed charge identity.** From `start_here.md` §2, $F(P) = L B_0(P) + \sum_{i=0}^{n-1} B_i(P) = \sum_{i=0}^{n-1} u_i B_i(P)$ where $u_0 = L + 1 = 4$ and $u_i = 1$ for $i > 0$. With $S_i = \sum_{k=i}^{n-1} c_k$, $V_i = \lceil S_i / 100 \rceil$, $s_i = 100 V_i - S_i \in [0, 99]$, $r_i = V_i - V_{i+1} \in \{0, 1\}$ (since $1 \le c_i \le 100$), $b_i = B_i(U) - V_i \ge 0$, and $e_i(P) = B_i(P) - V_i \ge 0$, the recursion $d_n = 0$, $d_i = d_{i+1} + u_i(e_i - b_i)$ telescopes exactly to $d_0 = F(P) - F(U)$. Checked against `road.cpp` lines 51–59 and `grid.py` lines 18–20.
2. **Reservation conversion for arbitrary feasible $P$.** Let $P = \{G_1, \dots, G_m\}$ be *any* feasible partition with group maxima $M_1 > M_2 > \dots > M_m$ (arbitrary group count, arbitrary span, arbitrary interleaving). Each group $G_r$ with ordinary items $O_r$ (each a multiple of 5) and $t_r$ items of size 2 has remaining ordinary capacity $100 - \sum_{i \in O_r} c_i \ge 2 t_r$, which is a multiple of 5, hence $\ge 5 \lceil 2 t_r / 5 \rceil$. Writing $t_r = 5 q_r + \text{rem}_r$:
   - $\text{rem}_r = 0$: $q_r$ packets of (size 10, covers 5 twos), total size $10 q_r = 5 \lceil 2t_r/5 \rceil$, covers $t_r$.
   - $\text{rem}_r \in \{1, 2\}$: $q_r$ packets of (10, 5) + 1 pair of (5, 2), total size $10 q_r + 5 = 5 \lceil 2t_r/5 \rceil$, covers $5q_r + 2 \ge t_r$.
   - $\text{rem}_r \in \{3, 4\}$: $q_r + 1$ packets of (10, 5), total size $10 q_r + 10 = 5 \lceil 2t_r/5 \rceil$, covers $5q_r + 5 \ge t_r$.

   Ordering all reservations $(\rho_1, \dots, \rho_N)$ by descending original group maximum $M_{g(\rho_a)}$ and greedily assigning all size-2 items $j_1 > \dots > j_K$ in descending index order (exhausting each reservation before advancing, discarding unused reservations $\rho_{N'+1}, \dots, \rho_N$), let $f_a$ be the largest-index two assigned to $\rho_a$ ($1 \le a \le N'$). Suppose $f_a > M_{g(\rho_a)}$. Then every original group $G_r$ with $M_r \ge f_a$ has $M_r > M_{g(\rho_a)}$, so all its reservations precede $\rho_a$ in the list; hence $\sum_{b < a} \text{cap}(\rho_b) \ge \sum_{M_r \ge f_a} t_r \ge \#\{\text{twos} \ge f_a\}$, contradicting that $f_a$ is at least the $(1 + \sum_{b < a}\text{cap}(\rho_b))$-th two from the top. Therefore $f_a \le M_{g(\rho_a)}$ for every used reservation $\rho_a$.

   Opening each group $G_r$ at $M'_r = \max(O_r \cup \{f_a : a \le N', g(\rho_a) = r\})$ (or dropping $G_r$ if that set is empty) yields distinct maxima $M'_r \le M_r$, so $B_i(\pi) \le B_i(P)$ at every cut $i$. Because the opened groups with $M'_r \ge i$ physically pack all items in $\{i, \dots, n-1\}$ within capacity 100, $e_i(\pi) = B_i(\pi) - V_i \ge 0$ holds at every cut, and $d_0(\pi) \le d_0(P) = F(P) - F(U)$. Leftover credit at cut 0 and all-twos or zero-twos groups are handled cleanly (no terminal credit-zero requirement in `road.cpp`). **Sound.**

### 2.2 Slack identity, waste classes, and the $f_i$ zero-slack projection (Review Point 4)

At cut $i$ after placing item $i$, every physical reservation path satisfies the exact identity
$$5 \sum R_i + 2 c_i + w_i = 100 e_i + s_i,$$
where $R_i$ is the multiset of positive free rooms (in 5-unit increments), $c_i \in \{0..4\}$ is outstanding credit, and $w_i \ge 0$ is the number of size-5 pair reservations purchased on $\{i, \dots, n-1\}$:
- Base ($i = n$): both sides are 0.
- Step $i$: $\Delta(100 e + s) = 100 \Delta_{\text{open}} - c_i$, matching $\Delta(5 \sum R + 2 c + w)$ across all four transitions: ordinary item ($-5x$ or $+100-5x$), covered two ($-2$), uncovered two buying a pair ($-5+2+1 = -2$ or $+95+2+1 = +98$), uncovered two buying a 5-packet ($-10+8 = -2$ or $+90+8 = +98$).

Consequences:
1. $w_i$ is uniquely determined by $(e_i, c_i, R_i)$ at cut $i$ (`paid(z, key)` in `road.cpp` lines 114–120). Note the shortcut `if (w%5) return true;` is sound because `100*(z/5) + slack[i] - 2*(z%5) = 5*sum(R) + w >= 0` holds for every stored state (enforced by transitions, seed check `total >= 0`, and `check()`), so non-divisibility by 5 forces $w \ge 1$.
2. Along physical transitions, $w$ increases by $0$ or $1$ and never decreases (class transitions only Clean $\to$ Paid).
3. For any paid state ($w_i > 0$), at every subsequent cut $k \le i$ with $s_k = 0$, $100 e_k = 5 \sum R_k + 2 c_k + w_k \ge 1 \implies e_k \ge 1$.

### 2.3 Formal verification of the lookaheads $h_i(e)$ (`after`) and $f_i(e)$ (`extra`) (Review Points 1 & 2)

Let $C_0 = 0$, $C_k = \max(A, \min(80, 18 + \lfloor p_k / 5 \rfloor))$ for $1 \le k \le n$ with $p_0 = 0, p_{k+1} = \max(0, p_k + 4 b_k - 1)$ (`bound[0..n]` in `road.cpp` lines 64–70). Since $p_{k+1} \ge p_k - 1$, $C_k \le C_{k+1} + 1$ for all $k \in \{0, \dots, n-1\}$ (at $k = 0$, $C_0 = 0 \le A \le C_1$; asserted on line 69). Let $g_k = \mathbf{1}[8 \mid k]$ (`growth(k)`, line 23).

Let $(J_n, J_{n-1}, \dots, J_0)$ be the concrete integer sequence of `second` values produced by a completed run (`J_n = C_n`, and `J_k` is `second` at the end of `trim_paid()` at step $k$). From lines 122–137:
- Before any cut, `second_prov = min(J_{k+1} + g_k, C_k)`.
- Every entry pushed to `prices` satisfies `score <= second_prov`, so if `prices.size() > cap`, `second = prices[cap] - 1 <= second_prov - 1 < second_prov`.
- Therefore, for all $k \in \{0, \dots, n-1\}$: **$J_k \le C_k$** and **$J_k \le J_{k+1} + g_k$**; in particular $J_0 \le C_0 = 0$.

Define a **legal suffix schedule** $\sigma$ from any state $(e, c, R, d)$ at cut $k$ (allowing arbitrary positive integer rooms $R$, including synthetic rooms $> 19$, with $w(s) := 100 e + s_k - 2c - 5 \sum R \ge 0$) as any sequence of legal placements/openings/reservation choices for items $k-1, \dots, 0$. Any legal fit automatically keeps $e_m \ge 0$ (if $e_{m+1} = 0$ and $r_m = 1$, then $5 \sum R + 2c \le s_{m+1} < c_m$, so no room fits and no covered two is possible), and $w_m \ge w(s)$ everywhere.

- **Lemma A (Pressure peak bound `after[i][j]`).** For every $i \in \{0, \dots, n-1\}$, every $j \in \{0, \dots, E+1\}$, and every legal suffix schedule $\sigma$ starting at cut $i$ with $e_i \ge j$ and price $d_i$,
  $$d_i + \text{after}[i][j] \le A + \max_{0 \le m \le i} (d_m - C_m),$$
  and $\text{after}[i][j]$ is nondecreasing in $j$.
  *Proof by induction on $i$:* At $i = 0$, $\text{after}[0][j] = A = A - C_0$, so LHS $= A + (d_0 - C_0) =$ RHS. For $i \ge 1$, $t = \max(0, j - r_{i-1}) \in \{0, \dots, E+1\}$ satisfies $e_{i-1} \ge \max(0, e_i - r_{i-1}) \ge t$ and $d_{i-1} = d_i + u_{i-1}(e_{i-1} - b_{i-1}) \ge d_i + u_{i-1}(t - b_{i-1})$ (note `road.cpp` line 89 uses `(i==1 ? first : 1)`, which is $u_{i-1}$). By IH, $d_i + u_{i-1}(t - b_{i-1}) + \text{after}[i-1][t] \le d_{i-1} + \text{after}[i-1][t] \le A + \max_{0 \le m \le i-1}(d_m - C_m)$. Also $d_i + (A - C_i) = A + (d_i - C_i) \le A + \max_{0 \le m \le i}(d_m - C_m)$. Taking the maximum yields the bound; monotonicity in $j$ follows immediately from monotonicity of $t$ and $u_{i-1} > 0$. $\square$

- **Lemma B (Paid-class bound `extra[i][j]`).** For every $i \in \{0, \dots, n-1\}$, every $j \in \{0, \dots, E+1\}$, and every legal suffix schedule $\sigma$ starting at cut $i$ with **$w(s) > 0$** (paid), $e_i \ge j$, and price $d_i$,
  $$d_i + \text{extra}[i][j] - J_i \le \max_{0 \le m \le i} (d_m - J_m).$$
  *Proof by induction on $i$:* At $i = 0$, $\text{extra}[0][j] = 0$, giving $d_0 - J_0 =$ RHS. For $i \ge 1$, $w_{i-1} \ge w(s) > 0$, so at cut $i-1$, $e_{i-1} \ge \max(0, e_i - r_{i-1})$ and if $s_{i-1} = 0$ then $e_{i-1} \ge 1$; hence $e_{i-1} \ge t' := \max(0, j - r_{i-1}, \mathbf{1}[s_{i-1} = 0]) \in \{0, \dots, E+1\}$ (matching `road.cpp` lines 84 and 92). Using $d_{i-1} \ge d_i + u_{i-1}(t' - b_{i-1})$ and $-J_i - g_{i-1} \le -J_{i-1}$ (since $J_{i-1} \le J_i + g_{i-1}$, matching `-growth(i-1)` on line 93) together with the IH at $i-1$:
  $$d_i + \big(\text{extra}[i-1][t'] + u_{i-1}(t' - b_{i-1}) - g_{i-1}\big) - J_i \le d_{i-1} + \text{extra}[i-1][t'] - J_{i-1} \le \max_{0 \le m \le i-1} (d_m - J_m).$$
  Combining with $d_i + 0 - J_i \le \max_{0 \le m \le i}(d_m - J_m)$ completes the induction. $\square$

### 2.4 Last-return induction, pruning while inside, rising ceilings, and adaptive self-consistency (Review Points 1, 2, 3, 4)

Fix the realized sequence $(J_n, \dots, J_0)$ from the completed run. There is **no circularity**: the proof holds for *any* fixed integer sequence satisfying $J_n = C_n$ and $J_k \le \min(C_k, J_{k+1} + g_k)$, because step $i$ generates seeds solely from the already-finalized $J_{i+1}$ (line 248, before `trim_paid()` runs) and then filters step $i$'s paid frontier against the chosen $J_i$ (retaining every paid state with `cost + extra[i][e] <= J_i`, discarding tied score classes at `prices[cap]` in full, and keeping all clean states). The adaptive DP computes the identical frontier to a non-adaptive DP supplied $(J_n, \dots, J_0)$ by an oracle.

For any physical reservation path $\pi$, define its active ceiling at cut $k$ as $\Theta_k(\pi) = C_k$ if $w_k(\pi) = 0$ (clean) and $J_k$ if $w_k(\pi) > 0$ (paid). Note $J_k \le \Theta_k(\pi) \le C_k$.

- **Case 0 ($d_0(\pi) > \Theta_0(\pi)$):** Since $d_0$ and $\Theta_0$ are integers, $d_0(\pi) \ge \Theta_0(\pi) + 1 \ge J_0 + 1 \ge \text{minimum}()$.
- **Case 1 ($d_0(\pi) \le \Theta_0(\pi)$):** Let $k^* \in \{0, \dots, n\}$ be the largest index such that $d_m(\pi) \le \Theta_m(\pi)$ for **all** $m \in \{0, \dots, k^*\}$.

**Why pruning by $h$ or $f$ of a state currently inside its ceiling causes NO gap:** If a state at cut $i$ has $d_i \le \Theta_i$ yet is pruned by `val + after[i][e] > A` or `cost + extra[i][e] > J_i`, then by Lemma A or Lemma B every continuation from it has $d_m > \Theta_m$ at some strictly later cut $m < i$. Hence that cut $i$ satisfies $i > k^*$; the path exits later and is re-seeded at its true *last* return $k^* < m < i$. Conversely, for every cut $i \le k^*$, $d_m \le \Theta_m \le C_m$ holds for **all** $0 \le m \le i$, so Lemmas A and B guarantee $d_i + \text{after}[i][e_i] \le A$ and (when paid) $d_i + \text{extra}[i][e_i] \le J_i$ — neither test can prune the representative on $\{0, \dots, k^*\}$.

**Base at $k^*$:**
- If $k^* = n$, the initial clean state $(e=0, c=0, R=\emptyset, \text{cost}=0)$ sits in `cur[0]` with $\pi$ itself as a valid suffix schedule staying within $\Theta_m$ for all $m \le n$.
- If $k^* < n$, let $i = k^*$. Then $d_{i+1} \ge \Theta_{i+1} + 1$ and $d_i = d_{i+1} + u_i(e_i - b_i) \le \Theta_i$. All three possible class transitions are covered by `road.cpp` lines 233–257:
  1. **Clean $\to$ Clean ($w_{i+1} = w_i = 0$):** $C_{i+1} + 1 + u_i(e_i - b_i) \le d_i \le C_i \le C_{i+1} + 1$. Thus $e_i < b_i$ if $C_i \le C_{i+1}$, and $e_i \le b_i$ if $C_i = C_{i+1} + 1$, so $e_i < \text{stop}$ (line 239 increments `stop` when `q.bound[i] > priorLimit`). Clean seed price $v = C_{i+1} + 1 + u_i(e_i - b_i) \le d_i$, $T = 100 e_i + s_i - 2c_i = 5 \sum R_i \ge 0$ is a multiple of 5, single room $T/5 = \sum R_i$ has waste $0$ (clean), both `paidPrice + after[i][e_i] <= A` (since $J_{i+1} \le C_{i+1} \implies \text{paidPrice} \le v$) and `v + after[i][e_i] <= A` hold by Lemma A, and `trim_paid()` retains all clean states.
  2. **Clean $\to$ Paid ($w_{i+1} = 0, w_i > 0$) and Paid $\to$ Paid ($w_{i+1} > 0, w_i > 0$):** In both cases $\Theta_{i+1} \ge J_{i+1}$, so $J_{i+1} + 1 + u_i(e_i - b_i) \le \Theta_{i+1} + 1 + u_i(e_i - b_i) \le d_i \le J_i \le J_{i+1} + g_i$. Thus $e_i < b_i$ if $g_i = 0$, and $e_i \le b_i$ if $g_i = 1$, so $e_i < \text{stop}$ (line 239 increments `stop` when `growth(i)`). Paid seed price `paidPrice` $= J_{i+1} + 1 + u_i(e_i - b_i) \le d_i$. By the slack identity $T = 5 \sum R_i + w_i \ge 1 > 0$, so `total > 0` holds and the single room $\lfloor (T-1)/5 \rfloor = \sum R_i + \lfloor (w_i - 1)/5 \rfloor \ge \sum R_i$ accommodates all future items destined for $R_i$, while leaving waste $w_{\text{seed}} = T - 5 \lfloor (T-1)/5 \rfloor = 1 + ((T-1) \bmod 5) \in \{1, 2, 3, 4, 5\} > 0$ (strictly paid, even when $5 \mid T$ — where clean and paid seeds have distinct keys $\{T/5\}$ and $\{T/5 - 1\}$ and both are emitted). Lemma A guarantees line 249 passes; Lemma B guarantees `paidPrice + extra[i][e_i] <= J_i`, so `trim_paid()` retains the paid seed.

In every case, the seed at cut $k^*$ admits a legal suffix schedule $\tilde{\sigma}$ (routing all future contents of $R_{k^*}$ into the single seed room) with identical excesses $e_m$, credits $c_m$, and waste class at every $m \le k^*$, and $\tilde{d}_m \le d_m(\pi) \le \Theta_m$ for all $m \le k^*$.

### 2.5 Forward propagation: dominance, exact-fill, width-23 merges, pooled strips, and zero-omission instrumentation (Review Point 5)

Inductive invariant $\mathcal{I}(k)$ for $k = k^*, k^*-1, \dots, 0$: after `trim_paid()` at cut $k$, some stored state $s \in \text{cur}[5 e_k + c_k]$ admits a legal suffix schedule $\sigma$ down to cut 0 with $d_m(\sigma) \le \Theta_m(\sigma)$ for all $m \in \{0, \dots, k\}$ and $d_0(\sigma) \le d_0(\pi)$.

Tracing one step $i \in \{k^*-1, \dots, 0\}$ (from cut $i+1$ to cut $i$):
1. **Peak filter (`line 176`):** Since $\sigma$ stays inside $C_m$ on $\{0, \dots, i\}$, Lemma A gives `val + after[i][t] <= A` whenever $t \ge 0$ (by monotonicity of `after` and $e_i(\sigma) \ge t$), so `fit` is true and line 176 does not skip $s$. If $t = -1$, line 176 does not trigger and $\sigma$ must open ($e_i = 0$), with `open` true by Lemma A.
2. **Covered two (`lines 177–181`):** If $c_i = 2$ and credit $> 0$, $t \ge 0$ is guaranteed by the slack identity ($s_{i+1} \ge 2 c_{i+1} \ge 2 = c_i \implies r_i = 0$), and the unique transition is inserted into `next`.
3. **Dominance lookup (`line 182`, `residual.h` lines 68–87):** Each dominance step within `cur[z]` merges two rooms $x, y$ ($x + y \le 19$) at equal $(e, c)$ and no higher cost. Because slot count strictly decreases, the dominance graph on `cur[z]` is acyclic even with cost ties (`<=`). Following dominance edges from $s$ reaches an undominated state $s^* \in \text{cur}[z]$ with `s*.cost <= s.cost`, identical $\sum R$ (hence identical waste $w$ and waste class), and a legal suffix schedule $\sigma^*$ (routing contents of $x$ and $y$ into $x+y$) preserving all $e_m, c_m, w_m$ and $d_m \le \Theta_m$.
4. **Exact-fill exchange (`lines 189–192`):** Within the fixed atom $(x, c_{\text{after}})$ chosen by $\sigma^*$ at step $i$, if $s^*$ has an exact room $r_{\text{ex}} = x$, `place` emits only the exact-fill successor $s'$.
   - *Case E1 ($\sigma^*$ put $x$ in a larger room $r_{\text{alt}} = y > x$):* In $s'$, $r_{\text{alt}}$ remains size $y = (y-x) + x$, accommodating all future atoms of both $r_{\text{alt}}$ and $r_{\text{ex}}$. Excesses, credits, waste $w_m$, and prices are unchanged.
   - *Case E2 ($\sigma^*$ opened a new group $g_{\text{new}}$ for $x$):* Let $M \subseteq \{i-1, \dots, 0\}$ be all future steps where $\sigma^*$ places an atom into $g_{\text{new}}$ or $r_{\text{ex}}$; their total size is $\le (20-x) + x = 20$. If $M = \emptyset$, omit the opening forever; otherwise delay the opening to $m^* = \max(M)$, placing $x_{m^*}$ in the new group and all remaining $M \setminus \{m^*\}$ into its residual $20 - x_{m^*}$. For every cut $m$ between $i$ and $m^*+1$ (or down to $0$ if $M = \emptyset$), $5 \sum R_m(\sigma^*) = 5 \sum R_m(\sigma') + 100$ while $c_m$ and $w_m$ are identical, so by the slack identity $100(e_m(\sigma^*) - 1) + s_m = 5 \sum R_m(\sigma') + 2c_m + w_m \ge 0 \implies e_m(\sigma') = e_m(\sigma^*) - 1 \ge 0$ (and $\ge 1$ whenever $w_m > 0$ and $s_m = 0$). For $m \le m^*$, $e_m(\sigma') = e_m(\sigma^*)$. Crucially, **all reservation choices (pair vs 5-packet) are unchanged**, so $w_m$ and the active class ceiling $\Theta_m$ are preserved at every cut, while every $d_m(\sigma') \le d_m(\sigma^*) \le \Theta_m$.
5. **Width-23 two-smallest merge (`lines 203–215`):** If $\sigma^*$ opens a group ($x \ne 20$) from a saturated 23-slot key (`slot(k, 22) != 0`), `road.cpp` merges the two smallest rooms $r_0 \le r_1$ into $r_0 + r_1$ before inserting $20 - x$. Since $e \le E = 14$ and $s_{i+1} \le 99$, $5 \sum_{m=0}^{22} r_m \le 1499 \implies \sum r_m \le 299 \implies r_0 + r_1 \le \lfloor 2 \cdot 299 / 23 \rfloor = 26 < 31$ (runtime-asserted `< 31`), so no second large slot can arise. Replacing $\{r_0, r_1\}$ with $\{r_0 + r_1\}$ preserves $\sum R$ (hence waste class $w$), feasibility of all future contents, excesses, and prices. In `-DSPLIT -DPRESSURE`, `++st.width` is compiled out and replaced by this merge.
6. **Zero-omission excess check (`lines 200–201`):** An opening is checked against `open` (`val + w + after[i][t+1] <= ceiling`) **before** `if (t+1 > E) { ++st.excess; return; }`. Because `H = array<Cost, E+2>` stores `after[i][E+1]`, Lemma A applies at $j = E + 1$: any opening rejected by `!open` at $t + 1 = E + 1$ is guaranteed to exceed $C_m$ at some $m \le i$, so pruning it without incrementing `st.excess` is sound. Conversely, any opening taken by $\sigma^*$ has `open == true` by Lemma A; since `dropped_E == 0` in every row of `split20000.csv`, $\sigma^*$ never exceeded $E = 14$.
7. **Key collision and `trim_paid()`:** Colliding keys in `next[z']` have identical $(e, c, R)$, hence identical waste $w$ and class, and retaining the strictly lower cost only strengthens $\mathcal{I}(i)$. At `trim_paid()`, clean states are kept unconditionally and paid states with $d_m \le J_m$ for all $m \le i$ pass `cost + extra[i][e] <= J_i` by Lemma B.
8. **Single-ceiling `KEEP` / `GUARD` / `PRICED` (`proof.md` § "Choosing the ceilings", `road.cpp` lines 281–319):** Unused in `-DSPLIT`, audited for completeness. Nonincreasing $C_i \le C_{i+1}$ with $A = 0$ ensures `val + after[i][e] <= C_{i+1}` during generation and `<= C_i` after cuts; `GUARD` pooling takes $(\min \text{cost}, \max \sum R)$ per $(e, c)$ preserving nonnegative waste and future feasibility; `PRICED` changes only the rank threshold while filtering all keys against the resulting cutoff. **Sound.**

### 2.6 Terminal check and excess coverage (Review Point 7)

In `-DSPLIT -DPRESSURE -DTAIL`, `-DFULL` is undefined: `after[0][j] = A` and `extra[0][j] = 0` for all $j = 0, \dots, E+1$. At cut $0$, `minimum()` computes $\min(J_0 + 1, \min_{z=0}^{N-1} \min_{r \in \text{cur}[z]} r.\text{cost})$, covering all terminal excesses $e_0 \in \{0, \dots, 14\}$ and all credits $c_0 \in \{0, \dots, 4\}$. Any partition with $e_0 > 14$ that stayed inside its ceilings from $k^*$ to $0$ would have transitioned from $14$ to $15$ at some step $m \le k^*$ with `open == true` (since $k^* = 0$ has $e_0 \le b_0 = 0 \le 14$, and $k^* > 0$ starts at $e_{k^*} \le b_{k^*} \le 4$), which is ruled out by `dropped_E == 0`. Thus $\text{minimum}() \le d_0(\pi) \le F(P) - F(U)$ for **every** feasible partition $P$.

---

## 3. Code, Representation, and Arithmetic Audit (Review Point 6)

1. **`relax.sh` header assembly & `seed.h` 128-bit encoding:** `relax.sh` splices `seed.h` in place of lines 15–27 of `research/A2b/residual.h`. `Key = __uint128_t` packs 23 sorted 5-bit slots in bits `0..114` (`mask115 = (Key(1) << 115) - 1`) and a 13-bit extension in bits `115..127` for the unique large slot in $[31, 8191]$, marked by 5-bit value `31`.
   - Maximum shift is `5 * 22 = 110 < 128` (no shift UB).
   - `insert_room` asserts `0 < x && x < 8192 && !slot(k, 22)` so `(k & mask115 & ~mask) << 5` cannot spill into bits `115..127`.
   - `assert(!high)` enforces at most one slot $\ge 31$; structurally, large slots originate only from seeds (`k = 0`, size $\le \lfloor 1499/5 \rfloor = 299 < 8192$), only shrink on placement (`erase_at` clears `high` when `slot(k, j) >= 31`), and merges/openings/dominance only produce slots $\le 26 < 31$.
   - `dominated()` iterates `x + y <= 19`, leaving any large slot untouched while preserving `high`.
2. **64-bit arithmetic and `INF`:** `Cost = int64_t`, `INF = INT64_MAX / 4` ($\approx 2.3 \times 10^{18}$). On $n = 300{,}000$, $E = 14$, $\max b_i = 4$, $A = 36$, $C_i \in [0, 80]$: `after` $\in [-44, 4.5 \times 10^6]$, `extra` $\in [0, 4.5 \times 10^6]$, `r.cost` and `second` $\in [-2 \times 10^6, 80]$ (actual minimum in `split20000.csv`: `-105`, min $J$: `-71`). `pressure` $\le 4.5 \times 10^6 \ll \text{INT\_MAX}$, `total` $\le 1499$, `rows.size()` $\le 1.42 \times 10^6 \ll \text{INT\_MAX}$, `table.size()` stays power-of-2 with load factor $< 0.5$. Zero overflow risk.
3. **Checkpoint serialization (`save`/`load`):** Serializes and restores every mutable member of `DP` (`i`, `limit`, `second`, `cuts`, all 75 `cur` layers) with `assert(cap == limit && second <= q.bound[i+1])`, EOF check, and full `check()` invariant scan. `grid.py` enforces contiguous `hi == previous lo` across batches.
4. **General-instance fail-closed behavior:** On arbitrary inputs with $b_i > E$ (or $b_i = E$ where $C_i$ or $J_i$ rises), `road.cpp` line 244 (`assert(stop <= E + 1)`) aborts rather than silently omitting seeds (verified experimentally in Check B below when an unconstrained random $n = 45$ incumbent hit $b_i \ge 15$).

---

## 4. Independent Adversarial & Clean-Room Verification Results

All solver/fuzz tests ran inside the pinned Docker image `santa-research-compute:1` via `compute/run.sh` (no network, read-only root). Total container compute used: **141.65 CPU-s (2.36 CPU-min)** of the 15 CPU-min budget.

| Check | Scope & Method | Result | CPU-s |
|---|---|---|---:|
| Hash, UB & table audit | `shasum -c SHA256SUMS`, `validation/check.py`, `research/A2e/audit.py`, independent Python profile check of `split20000.csv` ($J_i \le C_i$ on all 302 rows) | **PASS** | host (<1s) |
| `seed.h` + `residual.h` differential fuzz | C++ fuzz harness vs `std::vector<int>`: 20,000 × 80 random insert/erase ops (up to 23 slots, large slots 31..8191) + 2,000 random `dominated()` layers with large slots | **PASS** (0 discrepancies) | incl. below |
| Adversarial exact oracle suite (`D=23` & `D=2` `STRESS`) | Targeted evil cases (5-pair $w=5$ with `total%5==0`, rising $C_i$ & $g_8=1$, OPT with strictly more groups than incumbent $e_0 > b_0$ in clean & paid classes, zero-slack cuts, leftover credit, 4,015-item 5-pair transfer saving 3,208) + 500 random exact cases (`tools/oracle/exact.py`, $n=5..14$, 3 incumbents, offsets 0/1/7/1173, bands 0..36, limits 0..20000) | **PASS**: 15,140 normal checks (`over=0, dropped=0`) + 15,140 `STRESS` checks (`over=0, merges=586,386, dropped=0`) | 24.77 |
| Clean-room Python re-implementation vs `road.cpp` | Independent pure-Python DP written solely from `proof.md` (unbounded `int`, tuple rooms, no shared C++) compared against `road.cpp` on: (a) 60 random cases ($n=6..20$), (b) canonical tight suffix `[299199, 300000)` (`OFFSET=299199, LIMIT=200`, 1,169,742 rows), (c) canonical slice `[299200, 300000)` (`OFFSET=0, LIMIT=50`, 115 cuts, 1,192,851 rows), (d) canonical slice `[299940, 300000)` (`D=2 STRESS`, 171 merges, 836 rows) | **PASS**: bit-exact agreement on `min_delta`, `J`, `rows`, `peak`, `merges`, and `cuts` in all 4 suites | 17.84 (+6.81 aborted assert) |
| Checkpoint save/load determinism | Canonical slice `[299200, 300000)` (`LIMIT=50`, 115 cuts): single run vs 16 sequential stop/save/load batches every 50 steps | **PASS**: bit-exact across all 16 reloads | incl. above |
| Negative-control mutant tests + longer feasible instances | 7 targeted soundness-breaking mutations of `road.cpp` tested across 6,745 exact checks + 4,792 longer instances ($n=18..45$): true binary `over=0` on all 11,537 checks; mutants M2 (drop `growth(i)` from `++stop`: **138** overestimates), M4 (use $C_{i+1}$ for paid seed: **927** overestimates), and M6 (drop $J_0+1$ fallback: **1,039** overestimates) immediately falsified | **PASS** (true binary 0 overestimates; critical mutants caught) | 65.45 |
| Partial fresh canonical replay `[290000, 300000)` | Fresh build (`relax.sh -DSPLIT -DPRESSURE -DTAIL`, `LIMIT=20000`) from empty suffix through 290,000 compared row-by-row against `experiments/E-A2e/split20000.csv` | **PASS**: exact match on all 10 blocks × all 12 non-timing columns | 26.78 |

---

## 5. Minor Expository Notes (Non-Blocking)

1. **Terminal formula notation:** Always state the two-ceiling lower bound as $F(U) + \min(J_0 + 1, \min \text{stored final price})$ (matching `proof.md` line 419 and `road.cpp` line 330), not $C_0 + 1$.
2. **Future-peak pruning exposition:** `proof.md` (lines 126–129, 155–156, 406–418) would read even more transparently if it stated explicitly that $h_i$ and $f_i$ may prune states whose *current* $d_i$ is inside its ceiling, and why this does not affect the last-return induction (any such pruned state is guaranteed to exit its ceiling strictly later, so $i > k^*$).
3. **General-instance assertion boundary:** Document that `assert(stop <= E + 1)` requires $\max_i b_i \le E$ (or $\le E - 1$ at ceiling-rise indices); on the canonical instance $\max_i b_i = 4 \ll 14$, and the assertion fails closed otherwise.

---

## 6. Condition for Promotion to Proven Global Optimum

The mathematical argument and C++ implementation are sound. To promote **10,245,623,436** (`data/ub_a2b.json`) to **proven global optimum** under `start_here.md` §5:

1. **Complete independent full replay:** Run `sh research/A2e/replay.sh "$d"` from an empty directory on the pinned tree through `lo = 0` (~13.2 CPU-min, 1 CPU, 2 GiB), verifying `compare.py` matches `experiments/E-A2e/split20000.csv` (`rows=4662310653`, `peak=1412903`, `merges=89`, `cuts=22824`, `dropped_D=0`, `dropped_E=0`, `J=0`, `terminal=0`) without the author's mid-run script/commit discontinuity at 212422.
