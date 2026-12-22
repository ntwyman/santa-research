# G1 Independent Proof Review — Round 7 Reservation Lower Bound

- **Reviewer:** G1 (independent third model family)
- **Claim under review (H0):** For the canonical alphabet ($c_i \in \{2\} \cup \{5, 10, \dots, 100\}$), $W = 100$, $L = 3$, the santai Round 7 calculator `levels.cpp` returns, for every cap $K \ge 1$ and $H = C = 4$, a valid lower bound on the global optimum of the ordered capacitated partition problem (`start_here.md` §2).
- **Sources consulted for Part 1 (exclusively):** `start_here.md` (§2, §5) and pinned `santai @ 7faa387`: `research/lower_bounds.md`, `research/lead/r5/reservations.md`, `research/lead/round6.md`, `research/math/force.md`, `research/math/r7/README.md`, `solvers/experiments/math/r7/levels.cpp`. Neither `research/A1/r7-audit.md` nor `research/A3b/proof-obligations.md` was read prior to committing Part 1.

---

## Part 1 — Independent Proof and Code Audit

### 1.1 Exact Problem Formulation and Consolidated Inductive Invariant

Let $C = (c_0, \dots, c_{n-1})$ with $n \ge 1$, $c_i \in \{2\} \cup \{5, 10, \dots, 100\}$, $W = 100$, $L = 3$.
For any feasible partition $P$ of $\{0, \dots, n-1\}$ into nonempty groups of sum $\le 100$, let $B_t(P) = |\{P_j \in P : \max(P_j) \ge t\}|$, $S_t = \sum_{i=t}^{n-1} c_i$, $B^{\mathrm{vol}}_t = \lceil S_t / 100 \rceil$ (for $0 \le t \le n-1$, with $S_n = B^{\mathrm{vol}}_n = 0$), $s_t = 100 B^{\mathrm{vol}}_t - S_t \in [0, 99]$, $\mathrm{rise}_i = B^{\mathrm{vol}}_i - B^{\mathrm{vol}}_{i+1} \in \{0, 1\}$, and $e_t(P) = B_t(P) - B^{\mathrm{vol}}_t \ge 0$. Because every $c_i > 0$, $B^{\mathrm{vol}}_t \ge 1$ for $t < n$, and
$$
F(P) = \sum_{P_j \in P} (4 + \max(P_j)) = 4 B_0(P) + \sum_{t=1}^{n-1} B_t(P) = \mathrm{LB}_{\mathrm{vol}} + \sum_{t=0}^{n-1} u_t e_t(P),
$$
where $u_0 = 4$, $u_t = 1$ for $t \ge 1$, and $\mathrm{LB}_{\mathrm{vol}} = 4 B^{\mathrm{vol}}_0 + \sum_{t=1}^{n-1} B^{\mathrm{vol}}_t$.

To separate the exact representation change from the DP relaxation, define the **reservation game** and a **valid future plan** $\Pi$ from time $m \in \{n, n-1, \dots, 0\}$ (after scanning $\{m, \dots, n-1\}$; items $\{0, \dots, m-1\}$ remain) at state $(e, r, U)$ with $e \in \mathbb{Z}_{\ge 0}$, $r \in \{0,1,2,3,4\}$, and finite multiset of positive integer residual capacities $U$ (in 5-lb units):

1. **Credit/piece schedule:** Starting from $r_m = r$, for $i = m-1, \dots, 0$ descending:
   - if $c_i \ne 2$: active piece $x_i = c_i / 5 \in \{1, \dots, 20\}$, $r_i = r_{i+1}$, waste increment $\delta_i = 0$;
   - if $c_i = 2$ and $r_{i+1} > 0$: no piece ($x_i = 0$), $r_i = r_{i+1} - 1$, $\delta_i = 0$;
   - if $c_i = 2$ and $r_{i+1} = 0$: choose either a 5-lb reservation ($x_i = 1, r_i = 1, \delta_i = 1$) or a 10-lb reservation ($x_i = 2, r_i = 4, \delta_i = 0$).
2. **Bin assignment:** Every active piece ($i < m$ with $x_i > 0$) is assigned either to one existing fictitious bin $\ell \in U$ (of capacity $u_\ell$, which may exceed $20$ after merging/pooling) or to one of a finite family of nonempty future bins $F_1, \dots, F_p$ of capacity $20$, obeying the capacity sum bound in every bin.
3. **Excess trajectory and future cost:** Each future bin $F_k$ opens at $M(F_k) = \max(F_k) \in \{0, \dots, m-1\}$. Let $o_i(\Pi) = |\{k : M(F_k) = i\}| \in \{0, 1\}$ (at most $1$ since at most one piece exists at index $i$). Define $e_m(\Pi) = e$ and $e_i(\Pi) = e_{i+1}(\Pi) + o_i(\Pi) - \mathrm{rise}_i$, and $\mathrm{cost}(\Pi) = \sum_{i=0}^{m-1} u_i e_i(\Pi)$.

**Key non-negativity lemma.** Suppose $(e, r, U, w)$ at time $m$ satisfies $w \ge 0$ and $5 \sum_{u \in U} u + 2 r + w = s_m + 100 e$. Then for *every* valid future plan $\Pi$ from $(m, e, r, U)$ and every $i \in \{0, \dots, m-1\}$, letting $\Delta_{i,m} = \sum_{j=i}^{m-1} \delta_j \ge 0$:
$$
5 \sum_{j=i}^{m-1} x_j = (S_i - S_m) + 2(r_i - r) + \Delta_{i,m} \le 5 \sum_{u \in U} u + 100 \sum_{j=i}^{m-1} o_j(\Pi),
$$
which simplifies (using $s_m + S_m = 100 B^{\mathrm{vol}}_m$, $B^{\mathrm{vol}}_i - B^{\mathrm{vol}}_m = \sum_{j=i}^{m-1} \mathrm{rise}_j$, and $100 B^{\mathrm{vol}}_i - S_i = s_i$) to
$$
s_i + 100 e_i(\Pi) - 2 r_i - (w + \Delta_{i,m}) = 5 \sum_{u \in U} u + 100 \sum_{j=i}^{m-1} o_j(\Pi) - 5 \sum_{j=i}^{m-1} x_j \ge 0.
$$
Since $r_i, w, \Delta_{i,m} \ge 0$ and $s_i \le 99$, this forces $100 e_i(\Pi) \ge -99$ and hence $e_i(\Pi) \ge 0$ for every $i < m$. Moreover, the remaining residual capacity of all open bins in $\Pi$ at time $i$ satisfies the exact same slack equation with $w_i = w + \Delta_{i,m}$.

**Inductive invariant $\mathcal{I}(m)$** (for fixed optimal partition $P^*$ with $F^* = F(P^*)$ and parameters $3 \le H \le 5$, $3 \le C \le H$, $K \ge 1$):
At time $m \in \{n, n-1, \dots, 0\}$ (immediately after `cur.swap(next)` and `trim`):

- **Structural invariants (all stored states):**
  - (S1) Every `st` in `cur[e].states` ($0 \le e < H$) has a valid packed key (at most 10 non-increasing positive 7-bit slots in bits $0..69$, credit $r \in \{0..4\}$ in bits $70..72$, bits $73..127$ zero), $0 \le \mathrm{st.waste} \le n - m$, $0 \le \mathrm{st.cost} \le 5(n - m + 3\mathbf{1}_{m=0}) < \mathrm{INF}$, and exact slack equality $5 \sum(\mathrm{slots}) + 2 r + \mathrm{st.waste} = s_m + 100 e$.
  - (S2) Every `far[r]` with `far[r].cost < INF` satisfies $0 \le \mathrm{far}[r].\mathrm{waste} \le n - m$, $\mathrm{far}[r].\mathrm{waste} \equiv s_m - 2 r \pmod 5$, and $0 \le \mathrm{far}[r].\mathrm{cost} < \mathrm{INF}$.
  - (S3) `cur[e].states.size() <= K + 4` for all $0 \le e < H$.
- **Witness invariant:** There exists a tuple $(e, r, U, w, \Pi)$ satisfying $e \ge 0$, $r \in \{0..4\}$, $w \ge 0$, $w \equiv s_m - 2r \pmod 5$, $5\sum_{u \in U} u + 2r + w = s_m + 100e$, and $\Pi$ a valid future plan from $(m, e, r, U)$, such that either:
  - **(Tracked)** $e < H$ and `cur[e].states` contains a state `st` encoding $(r, U)$ with `st.waste == w` and $\mathrm{st.cost} + \mathrm{cost}(\Pi) \le F^* - \mathrm{LB}_{\mathrm{vol}}$; or
  - **(Aggregate)** $e \ge H$ and `far[r].cost < INF`, `far[r].waste <= w`, and $\mathrm{far}[r].\mathrm{cost} + \mathrm{cost}(\Pi) \le F^* - \mathrm{LB}_{\mathrm{vol}}$.

At $m = 0$, $\Pi$ is empty ($\mathrm{cost}(\Pi) = 0$), so $\min(\text{all } \mathrm{cur}, \text{all } \mathrm{far}) \le F^* - \mathrm{LB}_{\mathrm{vol}}$, giving $\mathrm{base} + \mathrm{ans} \le F^*$.

---

### 1.2 Step-by-Step Verdicts

| # | Proof / algorithm step | Verdict | Reason |
|---|---|---|---|
| 1 | **Reservation exchange** (`reservations.md`) | **sound** | For any feasible partition $P^*$ with groups $P_j$ ($M_j = \max(P_j)$), ordinary items leave a remaining capacity $R_j$ divisible by 5, so $t_j$ twos satisfy $2 t_j \le R_j \iff 5 \lceil 2 t_j / 5 \rceil \le R_j$, realised by $\lfloor t_j / 5 \rfloor$ 10-lb reservations plus one 5-lb (if $t_j \bmod 5 \in \{1,2\}$) or one 10-lb (if $t_j \bmod 5 \in \{3,4\}$). Sorting all reservations $\mathcal{L} = (\tau_1, \dots, \tau_N)$ in non-increasing $M(\tau_k)$ order and popping the next reservation whenever $c_i = 2$ and $r = 0$ never exhausts the prefix $A_i = \{q : M(\tau_q) \ge i\}$: right before $i$, $r = 0$ gives $\sum_{q=1}^p d(\tau_q) = T_{\ge i} - 1 < T_{\ge i} \le \sum_{q \in A_i} d(\tau_q)$, forcing $p + 1 \in A_i$ and thus $M(\tau_{p+1}) \ge i$. Every opened group in the simulation opens at index $\le M_j$ and obeys capacity $100$, so $B^{\mathrm{sim}}_t \le B_t(P^*)$ for all $t$. (Minor exposition omission in prose: $B^{\mathrm{sim}}_t \ge B^{\mathrm{vol}}_t$ is not explicitly derived there, but holds immediately from $100 B^{\mathrm{sim}}_t \ge S_t + 2 r_t + w_t \ge S_t$.) Thus $\mathrm{OPT}(\text{reservation game}) \le F^*$. Reverse direction also holds (every bought reservation immediately covers the triggering index $i$, so no empty groups are created), giving equality of optima. Strictly requires canonical alphabet ($c_i \in \{2\} \cup 5\mathbb{Z}_{>0}$, $W=100$). |
| 2 | **Slack / residue equation** (`round6.md`, `r7/README.md`) | **sound** | Exact equality $5 \sum(\mathrm{slots}) + 2 r + w = s_m + 100 e$ holds at initialization ($0 = 0$) and is preserved by every transition: covered two ($-2 = -2$), ordinary placement ($-c_i = -c_i$), 5-lb reservation ($-5 + 2 + 1 = -2$), 10-lb reservation ($-10 + 8 = -2$), bin opening ($+100 - c_i$), 10-slot merge (sum preserved), `trim` pooling, and `far` exit. Moreover $2r + w \equiv s_m \pmod 5$ depends only on $(m, r)$—not on $e$ or history—so taking $\min w$ across discarded states at fixed $(m, e, r)$ or across histories/excesses in `far[r]` preserves exact divisibility of $s_m + 100 e - 2r - w$ by $5$. Key-collision dedup in `put` occurs only at identical $(m, e, r, \mathrm{slots})$, where exact equality already forces `a.waste == w`. On a covered two (`c[i]==2 && credit>0`), `assert(t >= 0)` is mathematically forced because $e = 0 \implies s_{i+1} = 5\sum + 2r + w \ge 2 \implies \mathrm{rise} = 0 \implies t = 0$. |
| 3 | **Exact-fill exchange** (`force.md`, `levels.cpp` lines 115–121) | **sound** | Fix a tracked state $(e, r, U, w)$ and valid future plan $\Pi$ with fixed remaining reservation schedule. When piece $i$ of size $x \ge 1$ matches some $u_{\ell^*} = x \in U$ and $t = e - \mathrm{rise}_i \ge 0$, swapping piece $i$ with the future pieces $A$ ($\sum_{k \in A} x_k \le x$) planned for $\ell^*$ works in all three cases: (i) if $i$ is already in a slot of size $x$, remove one copy of $x$ (no other piece can share it since all pieces have $x_k \ge 1$); (ii) if $i$ is in another existing slot $\ell'$, $A$ fits in $\ell'$ with unchanged openings and excesses; (iii) if $i$ opens a new future bin $F^*$ alongside pieces $B$, $A \cup B$ fits in $F^*$ (total $\le x + \sum_B x_k \le 20$). If $A \cup B = \emptyset$, $F^*$ disappears ($e_k$ drops by $1$ for all $k \le i$); otherwise $F^*$ moves its opening to $m' = \max(A \cup B) < i$ ($e_k$ drops by $1$ for $m' < k \le i$ and is unchanged for $k \le m'$). Two subtleties not spelt out in `force.md` both hold: (a) $o'_{m'}$ cannot become $2$ because piece $m'$ belongs uniquely to $F^*$, so $o_{m'}$ was $0$; (b) $e_k(\Pi')$ cannot drop below $0$ because $(i, t, r', U \setminus \{x\}, w')$ still satisfies the slack equality with $w' \ge 0$, so the non-negativity lemma enforces $e_k(\Pi') \ge 0$. Since $u_k > 0$, $\mathrm{cost}(\Pi') \le \mathrm{cost}(\Pi)$ with the reservation schedule unchanged. Crucially, when $e = H - 1$ and $\mathrm{rise}_i = 0$, applying the exchange *before* branching means the exchanged witness $\Pi'$ has $o_i(\Pi') = 0$ and remains at level $H - 1$, justifying the early `return` on line 120 that skips `pushFar`. Both reservation choices for uncovered twos run in separate `place` lambda calls (`place(1,1); place(2,4);`), so `return` never suppresses the other reservation choice. |
| 4 | **Ten-slot merge** (`levels.cpp` `add`, lines 54–66) | **sound** | Combining two residual slots $a, b$ into one fictitious slot $a + b$ preserves $\sum(\mathrm{slots})$ (hence the slack equation) and preserves feasibility of any valid future plan $\Pi$ (simply route the pieces planned for $a$ and $b$ into the combined slot $a + b$; reservation schedule, future bin openings $o_k$, and $\mathrm{cost}(\Pi)$ are unchanged). In `add(key, x)`, slots are maintained in non-increasing order from bit $0$ (largest) to bit $63$ (10th largest). When `key >> 63 != 0` (10 positive slots $s_0 \ge \dots \ge s_8 \ge s_9 > 0$), `x <= second` ($x \le s_8$) correctly merges the two smallest $\{x, s_9\}$ and inserts $x + s_9$ into the 9 slots $s_0 \dots s_8$; `x > second` correctly merges $\{s_8, s_9\}$ into $s_0 \dots s_7$ (producing 9 sorted slots with bit 63 zero) and then inserts $x$. Slot values never exceed the tracked total sum $\le \lfloor(99 + 100(H-1))/5\rfloor \le 99 < 128$ for $H \le 5$. |
| 5 | **Trim + pooled slot construction** (`levels.cpp` `trim`, lines 35–52) | **sound** | See Focus (a) and (c) below. Every discarded state at $(m, e, r)$ is replaced by one pooled state `(r, {q_pool}, cheapest[r], least[r])` with $q_{\mathrm{pool}} = (s_m + 100 e - 2r - \mathrm{least}[r]) / 5 \ge \sum U$. The pooled state satisfies exact slack equality with $\mathrm{least}[r] \ge 0$, embeds every discarded state's future plan with unchanged cost, and reduces accrued cost to $\mathrm{cheapest}[r] \le \mathrm{st.cost}$. Independent of $K$ and `nth_element` tie-breaking. |
| 6 | **Aggregate $e \ge H$ entry/stay/exit with charge $C$** (`levels.cpp` lines 84–100, 130) | **sound** | See Focus (b) below. Entry occurs only from $e = H - 1$ on $\mathrm{rise}_i = 0$ and $o_i = 1$ (no exact-fill), charging $C u_i \le H u_i = e' u_i$. Stay handles every witness with $e' \ge H$, advancing $(r, w)$ over all valid credit/reservation transitions and charging $C u_i \le H u_i \le e' u_i$. Exit handles every witness with $e' = H - 1$ (which necessarily has old $e = H$, $\mathrm{rise}_i = 1$, $o_i = 0$), creating a single pooled slot $q_{\mathrm{exit}} \ge \sum U'$ in `next[H-1]` at charge $(H - 1) u_i = e' u_i$. |
| 7 | **Index-0 multiplier** (`levels.cpp` line 80) | **sound** | `u = i ? 1 : 4` matches $u_0 = L + 1 = 4$ and $u_i = 1$ ($i \ge 1$) in $F(P) - \mathrm{LB}_{\mathrm{vol}} = 4 e_0(P) + \sum_{t=1}^{n-1} e_t(P)$, applied uniformly in `pushFar` (line 87), `far` exit (line 95), covered twos (line 108), exact fill (line 119), slot fit (line 127), and new bin opening (line 131). |
| 8 | **Final addition of the volume LB** (`levels.cpp` lines 78–82, 140–142) | **sound** | For $0 < c_i \le 100$ and $s_{i+1} \in [0, 99]$, `rise = (c[i] > slack)` equals $B^{\mathrm{vol}}_i - B^{\mathrm{vol}}_{i+1} \in \{0, 1\}$ and updates $s_i = s_{i+1} + 100\,\mathrm{rise}_i - c_i \in [0, 99]$. Since $B^{\mathrm{vol}}_t = \sum_{i=t}^{n-1} \mathrm{rise}_i$, we have $\mathrm{LB}_{\mathrm{vol}} = 3 B^{\mathrm{vol}}_0 + \sum_{t=0}^{n-1} B^{\mathrm{vol}}_t = \sum_{i=0}^{n-1} \mathrm{rise}_i (i + 4)$, which is exactly what `base` accumulates in `long long`. At $m = 0$, `ans` takes the minimum cost over all `far[r]` and all tracked `cur[e].states` (allowing any final credit $r_0 \in \{0..4\}$ and any final group count), so `base + ans <= F*`. |

---

### 1.3 Deep-Dive Checks (Focus Areas a–d)

#### (a) Pooling: combining `min(cost)` and `min(waste)` from different discarded histories

Suppose at time $m$, level $e < H$, credit $r$, the tracked witness $(e, r, U^*, w^*, \Pi^*)$ is matched by a state `st*` that is discarded by `trim` ($\mathrm{st}^*\!.\mathrm{cost} \ge \mathrm{cut}$). `trim` computes:
- `cheapest[r]` $= \min\{\mathrm{st.cost} : \mathrm{st} \text{ discarded at } (e, r)\} \le \mathrm{st}^*\!.\mathrm{cost}$ (possibly attained by history $A$),
- `least[r]` $= \min\{\mathrm{st.waste} : \mathrm{st} \text{ discarded at } (e, r)\} \le w^*$ (possibly attained by a *different* history $B$),
and inserts the single fictitious state $S^{\mathrm{pool}} = (e, r, \{q_{\mathrm{pool}}\}, \mathrm{cheapest}[r], \mathrm{least}[r])$ with $q_{\mathrm{pool}} = (s_m + 100 e - 2r - \mathrm{least}[r]) / 5$.

**Why every later transition still dominates the witness (and every real continuation):**
1. **Immediate dominance:** By exact slack equality on `st*` and on history $B$:
   - $s_m + 100 e - 2r - \mathrm{least}[r] = 5 \sum(\mathrm{slots}_B) \ge 0$ is an exact nonnegative multiple of $5$ (so `assert(slack >= 2*r + waste)` holds and `/ 5` is exact);
   - $5 q_{\mathrm{pool}} = s_m + 100 e - 2r - \mathrm{least}[r] \ge s_m + 100 e - 2r - w^* = 5 \sum_{u \in U^*} u$, so $q_{\mathrm{pool}} \ge \sum_{u \in U^*} u$.
   Redirecting all pieces assigned by $\Pi^*$ to existing bins in $U^*$ into the single pooled slot $q_{\mathrm{pool}}$ produces a valid future plan $\Pi'$ from $(m, e, r, \{q_{\mathrm{pool}}\})$ with the *exact same* reservation choices, future bin openings $o_k$, excesses $e_k$, and $\mathrm{cost}(\Pi') = \mathrm{cost}(\Pi^*)$. (If $q_{\mathrm{pool}} = 0$, then necessarily $\sum U^* = 0$, so $U^* = \emptyset$ and `(Key(r) << 70) + 0` is the canonical empty slot multiset.)
2. **Cost bound:** $\mathrm{cheapest}[r] + \mathrm{cost}(\Pi') \le \mathrm{st}^*\!.\mathrm{cost} + \mathrm{cost}(\Pi^*) \le F^* - \mathrm{LB}_{\mathrm{vol}}$.
3. **Why the lower waste $\mathrm{least}[r] < w^*$ cannot break *later* transitions:** Once we switch our inductive witness at time $m$ from $(e, r, U^*, w^*, \Pi^*)$ to the *new* witness $(e, r, \{q_{\mathrm{pool}}\}, \mathrm{least}[r], \Pi')$, the proof **never refers back** to $U^*$ or $w^*$! The new witness satisfies every premise of $\mathcal{I}(m)$ on its own:
   - $\mathrm{least}[r] \ge 0$ (since every history has $w \ge 0$), so by the non-negativity lemma every valid future plan (including any future exact-fill exchange $\Pi''$ triggered if a future piece happens to equal $q_{\mathrm{pool}}$!) still satisfies $e_k \ge 0$ for all $k < m$;
   - exact slack equality $5 q_{\mathrm{pool}} + 2r + \mathrm{least}[r] = s_m + 100 e$ holds, so all subsequent `put`, `trim`, and `far` transitions see exact waste equality and mod-5 congruence;
   - a strictly smaller `waste` only relaxes subsequent `trim` pooled sizes and `far` exit guards (`slack + 100*(H-1) >= 2*credit + w`).

Thus combining `min(cost)` and `min(waste)` from incompatible histories creates a fictitious state that strictly dominates every discarded witness and remains closed under every later transition (exact-fill, merge, pooling, `far` entry/exit).

#### (b) Aggregate ($e \ge H$): exit representability and excess charging

Suppose at time $m = i + 1$, the witness $(e, r, U, w, \Pi)$ is in the Aggregate branch ($e \ge H$, `far[r].cost < INF`, `far[r].waste <= w`, $\mathrm{far}[r].\mathrm{cost} + \mathrm{cost}(\Pi) \le F^* - \mathrm{LB}_{\mathrm{vol}}$). At step $i$, the new excess is $e' = e + o_i(\Pi) - \mathrm{rise}_i$ with $o_i(\Pi) \in \{0, 1\}$ and $\mathrm{rise}_i \in \{0, 1\}$, so $e' \ge H - 1$.

1. **Exhaustiveness of credit/waste transitions:** Lines 97–99 call `advance(r', increment)` for `(r, 0)` when $c_i \ne 2$, `(r - 1, 0)` when $c_i = 2, r > 0$, and *both* `(1, 1)` and `(4, 0)` when $c_i = 2, r = 0$. This matches every possible transition $(r, w) \to (r', w')$ of $\Pi$, with `w_new = far[r].waste + increment <= w'`.
2. **Representability of every real exit to $H - 1$:** Reaching $e' = H - 1$ from $e \ge H$ occurs **if and only if** $e = H$, $o_i(\Pi) = 0$, and $\mathrm{rise}_i = 1$. After step $i$, the witness's remaining residuals $U'$ satisfy $5 \sum_{u \in U'} u + 2 r' + w' = s_i + 100(H - 1)$. Since $\sum U' \ge 0$ and `w_new <= w'`, we automatically have:
   - `rise == 1`, and
   - $s_i + 100(H - 1) \ge 2 r' + w' \ge 2 r' + w_{\mathrm{new}}$.
   Hence the guard on line 94 **always passes** for any real exiting witness. Moreover, by cross-level mod-5 congruence ($w_{\mathrm{new}} \equiv s_i - 2 r' \pmod 5$), $q_{\mathrm{exit}} = (s_i + 100(H - 1) - 2 r' - w_{\mathrm{new}}) / 5$ is an exact nonnegative integer with $q_{\mathrm{exit}} \ge \sum_{u \in U'} u$. Redirecting all pieces planned for $U'$ into the single slot $q_{\mathrm{exit}}$ yields a valid future plan $\Pi'_{<i}$ from `(i, H-1, r', {q_exit})` with $\mathrm{cost}(\Pi'_{<i}) = \mathrm{cost}(\Pi_{<i})$, stored in `next[H-1]` with exact slack equality and `waste == w_new >= 0`.
3. **Charge is never above actual excess (including $e' = H - 1$ after a rise):**
   - **Entry** ($e = H - 1 \to e' = H$, line 130): `pushFar` adds `charge * u` $= C u_i \le H u_i = e' u_i$ (guarded by `charge <= threshold` on line 70; for H0, $C = H = 4$).
   - **Stay** ($e \ge H \to e' \ge H$, line 93): `pushFar` adds `charge * u` $= C u_i \le H u_i \le e' u_i$.
   - **Exit to $H - 1$ after a rise** ($e = H \to e' = H - 1$, line 95): line 95 puts into `next[H-1]` with cost `far[r].cost + (threshold - 1) * u` $= \mathrm{far}[r].\mathrm{cost} + (H - 1) u_i = \mathrm{far}[r].\mathrm{cost} + e' u_i$ — **exact**, never $C u_i$! (Line 93 also calls `pushFar` on the same branch, which only creates an extra fictitious stay state in `f[credit]` and can only lower or leave unchanged the DP minimum; the exiting witness follows line 95.)
   - **Index 0:** At $i = 0$, $u_0 = 4$ applies uniformly to entry, stay, and exit.
4. **Mixing histories in `far[r]`:** As in `trim`, `far[r].cost` and `far[r].waste` may come from different histories and even different actual excesses $e \ge H$. This is sound because $\mathcal{I}(m)$ requires only `far[r].cost <= cost_of_witness_history` and `far[r].waste <= w_wit`, while cross-level congruence $w \equiv s_m - 2r \pmod 5$ holds regardless of $e$.

#### (c) Dependence on $K$ and `nth_element` tie-breaking

1. **Validity is completely independent of $K$ and of cost ranking:** In `trim`, *any* partition of `states` into kept and discarded subsets is sound as long as every discarded state is pooled into its credit class `r` via `min(cost)` and `min(waste)`. Neither the cost-based ranking nor the specific value of $K \ge 1$ enters the soundness proof—they affect only tightness and runtime. (Larger $K$ is not guaranteed to be monotonically tighter because changing trim times alters future pooling, which `r7/README.md` correctly notes; this does not affect validity.)
2. **Independence of `nth_element` tie-breaking (even for determinism!):** Line 38 places the $k$-th smallest `.cost` value into `cut = states[k-1].cost`. This threshold `cut` depends *only* on the multiset of costs, not on how `nth_element` orders tied elements. Line 43 then keeps states with **strict** inequality `st.cost < cut` and pools *all* states with `st.cost >= cut` (including all ties at `cut`). Because `put` and `trim` combine values using commutative/associative `min`, neither validity nor the exact numerical output depends on `nth_element` tie-breaking or iteration order.
3. **Edge case $K = 1$ and duplicate keys:** When $K = 1$ and `states.size() > 1`, `cut` is the minimum cost, so `j = 0` and all states are pooled by `r` into at most $5 = K + 4$ states. In general, at most $K - 1$ states satisfy `st.cost < cut`, so `j <= K - 1` and after pushing up to 5 pooled states, `states.size() <= K + 4`. Note a minor quirk: `trim` pushes pooled states directly into `states` without checking if that single-slot key already exists in `states[0..j-1]`. This is completely benign: `states.size() <= K + 4` still holds, `cur[e].slots` is never consulted during expansion, `clear()` still resets every entry in `used`, and the next step's `put` deduplicates via `min`. (Range-for mutation `states[j++] = st` on line 43 is also well-defined in C++17 since `st` is copied by value, `j <= current_index`, and `states` does not reallocate.)

#### (d) Code-vs-text fidelity (`levels.cpp`): integer division, key packing, overflow, and guards

| Check | Result | Verification against `levels.cpp` |
|---|---|---|
| **Input / parameter guards** (lines 69–72) | Matches spec, **with explicit CLI cap on $K$** | Enforces $1 \le n \le 300{,}000$, $3 \le H \le 5$, $3 \le C \le H$, $1 \le K \le 100{,}000$, and $c_i \in \{2\} \cup \{5, 10, \dots, 100\}$. Hardcodes $W = 100, L = 3$. **Caveat for H0 ("every cap $K \ge 1$"):** mathematically the algorithm is sound for all $K \ge 1$, but `levels.cpp` line 70 fails closed (exit code 1) for $K > 100{,}000$. If a larger $K$ is ever run by raising line 70, `Layer(int width)` line 19 (`int(slots.size()) < 64 * (width + 8)`) would overflow signed 32-bit `int` for $K > 16{,}777{,}207$ unless widened to `size_t`. |
| **Integer division** (lines 50, 95, 134) | **Exact** | Line 50 (`trim`): `slack - 2*r - waste` is nonnegative (asserted line 49) and $\equiv 0 \pmod 5$. Line 95 (`far` exit): `slack + 100*(threshold-1) - 2*credit - w` is nonnegative (guarded line 94) and $\equiv 0 \pmod 5$. Line 134: `c[i] / 5` when `c[i] != 2`, where line 72 guarantees `c[i] % 5 == 0`. Thus C++ truncating `/` equals exact division and floor division everywhere. |
| **Key packing widths** (lines 10, 12, 50, 54–66, 95, 104–131) | **Exact, no overflow for $H \le 6$** | `Key = __uint128_t`. Bits `0..69`: 10 slots $\times$ 7 bits (`MASK = (Key(1) << 70) - 1`). Bits `70..72`: credit $r \in \{0..4\}$ (`Key(r) << 70`). Bits `73..127`: always $0$. For $H \le 5$, tracked $e \le 4$ gives $s_m + 100 e \le 499$, so total slot sum $\le \lfloor 499 / 5 \rfloor = 99 < 128$ (for $H = 4$, $\le 79 < 128$). No individual slot or merged pair in `add` can reach $128$. All shifts are `< 128` on unsigned 128-bit `Key` (zero UB). Slot deletion `(key & mask) + ((key >> 7) & ~mask)` at lines 119 and 127 cleanly deletes slot `j/7` (or `a/7`) and pads bit `63..69` with $0$. (Note: raising $H$ to $\ge 7$ would reach slot sum $139 \ge 128$ and silently corrupt keys; line 70's `threshold <= 5` prevents this.) |
| **Cost / waste / objective overflow** (lines 11, 78, 82, 140–142) | **Safe** | `cost` (`int`) increases by at most $\max(H-1, C) \le 5$ for $i \ge 1$ and $4 \cdot 5 = 20$ for $i = 0$, so `cost <= 5(n + 3) <= 1,500,015 << INF = 10^9 < 2^{31}-1$. `waste` (`int`) $\le n \le 300{,}000 \ll \mathrm{INF}$. `base` (`long long`) $\le \sum_{i=0}^{n-1} (i + 4) = n(n + 7)/2 \approx 4.5 \times 10^{10} \ll 2^{63} - 1$. `base + ans` uses `long long` and cannot overflow. |
| **Hash table capacity** (lines 18–20, 25–34) | **Safe (load factor $< 0.35$)** | Each destination layer `next[d]` receives puts from at most: `cur[d + rise]` ($\le K + 4$ states $\times$ at most $2 \times 10 = 20$ fits), `cur[d + rise - 1]` ($\le K + 4$ states $\times$ at most $2$ openings), and `far` (at most $6$ exits when $d = H - 1, \mathrm{rise} = 1$). Total puts $\le 22(K + 4) + 6 = 22K + 94 < 64K + 512 = 64(K + 8) \le \mathrm{slots.size()}$ for every $K \ge 1$. Linear probing always terminates; full 128-bit `a.packed == k` comparison ensures hash collisions never cause false merges. |

### 1.4 Part 1 Preliminary Assessment

Every mathematical step of the Round 7 proof is **sound**, and `levels.cpp` faithfully implements the relaxation with exact integer arithmetic, valid key widths, safe hash-table sizing, and no overflow or tie-breaking hazards across all guarded inputs ($1 \le n \le 300{,}000$, $1 \le K \le 100{,}000$, $3 \le H \le 5$, $3 \le C \le H$, canonical alphabet, $W = 100, L = 3$). The underlying algorithm is sound for **all** $K \ge 1$ (with the sole implementation caveat that `levels.cpp` line 70 rejects $K > 100{,}000$ by exiting 1, and lifting that CLI guard past $K = 16{,}777{,}207$ would require widening `slots.size()` arithmetic in `Layer`).

---

## Part 2 — Comparison with `research/A1/r7-audit.md` and `research/A3b/proof-obligations.md`

*(Written strictly after committing Part 1 at `3a6372a`.)*

### 2.1 Evaluation of `research/A1/r7-audit.md`

- **Correctness of A1's consolidated invariant `Inv(i)`:** **Correct.** A1's virtual witness $(\sigma, \Pi)$ with a tracked-state vs. virtual-far split (`far[r].cost <= cost*`, `far[r].waste <= w*`) and witness replacement upon pooling/exit captures the exact mechanism that makes cross-history `(min cost, min waste)` combinations sound. A1's checkpoint refinement (`cost_σ <= sum_{t>=i} u_t x_t(P)` and `Φ(Π) <= sum_{t<i} u_t x_t(P)`) is also **correct**—in fact, pointwise $x_t(\Pi) \le x_t(P)$ for all $t < i$ is preserved across every transition (reservation exchange, exact-fill exchange, merge, trim, `far` entry/stay/exit).
- **Completeness of `Inv(i)` — three minor formal omissions (all repairable):**
  1. **Missing explicit $w \ge 0$ and cross-level mod-5 congruence in `Inv(i)` itself.** A1's `Inv(i)` states `5·ΣΣ + 2r + w = s_i + 100e` without explicitly requiring $w \ge 0$, $w^* \ge 0$, $\mathrm{far}[r].\mathrm{waste} \ge 0$, and $\mathrm{far}[r].\mathrm{waste} \equiv s_i - 2r \pmod 5$. Although A1 mentions `s - 2r - w ≡ 0 (mod 5)` later in the step table, these clauses belong inside `Inv(i)`: $w \ge 0$ is required both for `r >= 1 => s + 100e >= 2` on covered twos and for proving that an exact-fill exchange (which lowers future openings) cannot drive $x_t(\Pi') < 0$; and $\mathrm{far}[r].\mathrm{waste} \equiv s_i - 2r \pmod 5$ is required to guarantee that `(s + 100(H-1) - 2r - far.w) / 5` on `far` exit is exact and restores exact slack equality at tracked level $H - 1$.
  2. **Witness-only vs. global structural invariants.** `Inv(i)` only constrains the single virtual witness, omitting the global structural invariants (Part 1 §1.1 S1–S3) on *every* stored state in `cur[e]` and `far[r]`. In `levels.cpp` (compiled without `-DNDEBUG`), `assert(t >= 0)` (line 107) and `assert(slack >= 2*r + waste)` (line 49) run on *all* reachable states, not just the witness; exact equality on all tracked states is also what makes `put()`'s `min(waste)` vacuous and ensures `trim`'s `least[r]` obeys `slack >= 2*r + waste` and congruence mod 5.
  3. **Exact-fill exchange delayed-opening checks.** A1 leaves implicit two small steps when an opening $F^*$ moves from $i$ to $m' = \max(A \cup B) < i$: (i) $o'_{m'}$ cannot become $2$ because piece $m'$ belongs uniquely to $F^*$ (so $o_{m'} = 0$), and (ii) $x_t(\Pi') \ge 0$ still holds on $(m', i]$ via $w' \ge 0$ and the slack equation.
- **Disagreements / minor factual discrepancies with Part 1:**
  1. **Hash insert bound (A1 line 46):** A1 states "at most `22(K+4)+16` inserts" per destination layer; the exact bound is `22(K+4)+6` (at most 6 `advance` calls from `far`: 2 from `r = 0` and 1 each from `r = 1..4`, matching `r7/README.md`). Harmless since both are well below `64(K+8)`.
  2. **CLI cap and large-$K$ `int` width limit:** A1 does not note that `levels.cpp` line 70 exits 1 for `K > 100,000` (or `n > 300,000`), nor that lifting `K` past `16,777,207` would overflow 32-bit `int` in `Layer(int width)` line 19.

### 2.2 Evaluation of `research/A3b/proof-obligations.md`

- **Correctness & completeness of `(INV-σ)`:** A3b's `(INV-σ)` is intentionally a high-level sketch of the cost inequality rather than a full consolidated invariant: it omits the tracked-vs-aggregate (`far`) split, componentwise `far[r].waste <= w*`, exact slack equality, $w \ge 0$, mod-5 congruence, and global structural invariants S1–S3. However, A3b's 13-row weight-dependence decomposition is **well-structured and accurate** in identifying every step where $\sigma \ge 0$ enters.
- **Concrete disagreement with Part 1 — `nth_element` tie-breaking (A3b Step 11(c), line 50):**
  - A3b claims: *"with many zero weights many states tie at the cut — `nth_element` tie order is implementation-defined, so the value can depend on the standard library (strength/reproducibility, not validity)."*
  - **Disagreement:** This is **incorrect** for both `levels.cpp` (lines 38–46) and `tools/hybrid/wlevels.cpp` (lines 48–56). `nth_element` is used *solely* to compute the scalar $k$-th order statistic `cut = states[k-1].cost`, which is uniquely determined by the multiset of costs regardless of tie ordering. The filtering loop then keeps states with **strict** inequality `st.cost < cut` and pools **all** states with `st.cost >= cut` (including every tie at `cut`) via commutative/associative `min`. Because `put` and `pushFar` also combine collisions via `min`, **both validity and the exact numerical output are 100% deterministic and independent of `nth_element` tie-breaking and the C++ standard library**, even under arbitrary zero weights. (With many zero weights, if $\ge K$ states tie at `cut = 0`, `j = 0` pools all of them—a deterministic loss of bound *strength*, not stdlib nondeterminism.)
- **Resolution of A3b's open proof obligations for Claim W ($\sigma_t \ge 0$):**
  Our Part 1 proof settles all open obligations in `proof-obligations.md` affirmatively for `tools/hybrid/wlevels.cpp`:
  - **Step 2 (Reservation exchange):** Holds **pointwise** ($B^{\mathrm{sim}}_t \le B_t(P^*)$ for every $t$), hence preserves $\sum_t \sigma_t B_t$ for all $\sigma_t \ge 0$ (and fails for $\sigma_t < 0$).
  - **Step 3 (Choice of $P^*$):** Induction applies to any feasible partition $P$, hence any $\sigma$-optimal $P^*$.
  - **Step 4 (Exact-fill exchange):** Holds **pointwise** ($e_k(\Pi') \le e_k(\Pi)$ for every $k \le i$, including delayed openings), hence preserves $\sum_{k \le i} \sigma_k e_k$ for all $\sigma_k \ge 0$.
  - **Step 6 (Witness at $e' = H - 1$ after a rise):** Always routed through the `far` exit branch at charge $(H - 1)\sigma_i$ with weight-free feasibility `slack + 100(H-1) >= 2*credit + w`, never overcharged by $C \sigma_i$.
  - **Steps 8 & 11(a)–(b):** Neither `far` minima nor `trim` pooling depends on history identity or kept-set properties; `slack >= 2r + waste` is weight-free.
  - **Step 13 (`wlevels.cpp` arithmetic):** Verified directly on `tools/hybrid/wlevels.cpp`: `Cost = int64_t`, `INF = 2^62`, input guard checks `0 <= x <= 2^58` before `tot += x` (so `tot <= 2^59 < 2^63 - 1`, no overflow) and rejects `tot > 2^58`; every state cost $\le 5 \sum \sigma \le 5 \cdot 2^{58} < 2^{61} < \mathrm{INF}$; `base` uses `__int128` ($\le 2^{58} \cdot 3 \cdot 10^5 < 2^{77}$); no `int` remains on any cost path (`waste` remains `int`, bounded by $n \le 300{,}000$, with `INT_MAX` sentinel).

---

## Part 3 — Targeted Boundary Checks and Final Verdict

### 3.1 Targeted Exact Sanity Check

Compiled `tools/hybrid/levels_orig.cpp` (sha256 `5a15228340751311d22f0ed0a2150dcfa59bec0ad56f31e06aa4e9533435f480`, matching `santai @ 7faa387`) inside `compute/run.sh` (`clang++ -O3 -std=c++17`, assertions enabled, 0.21 s wall / < 0.01 CPU-min) and checked against `tools/oracle/exact.py` across 7 hand-crafted boundary fixtures $\times$ `(H, C) ∈ {(3,3), (4,4), (5,5)}` $\times$ `K ∈ {1, 2, 4, 16, 2048}` (105 comparisons total):

| Fixture | $n$ | Exact OPT | `H=C=4`, `K=1` | `H=C=4`, `K=2048` | Edge case exercised |
|---|---:|---:|---:|---:|---|
| `[2]` | 1 | 4 | 4 | 4 | Minimal uncovered two at $i = 0$ |
| `[100]` | 1 | 4 | 4 | 4 | Full-capacity item ($20 - x = 0$) |
| `[45, 60] + [55]*7` | 9 | 68 | 68 | 68 | Exact-fill at $e = H - 1 = 3$, `rise = 0` (early `return` before `pushFar`) |
| `[2, 5] + [55]*9` | 11 | 90 | 90 | 90 | `far` exit $e = 4 \to 3$ at $i = 0$ (`u = 4`) on `rise = 1` with `c[0] = 2, s_1 = 0` |
| `[2, 2, 2] + [55]*9` | 12 | 99 | 99 | 99 | `far` exit $e = 4 \to 3$ at $i = 0$ on `rise = 1` with `c[0] = 2, s_1 = 1` |
| `[2,55,2,45,2,35,2,25,2,65,2,55]` | 12 | 35 | 35 | 35 | Forced `K = 1` pooling with mixed waste histories |
| `[55]*11` | 11 | 99 | 90 | 90 | 11th slot merge in `add` (at $H = 5$) and $e = 5$ clipping (at $H = 4$) |

Result: **0 overestimates, 0 assertion failures** across all 105 checks, and `levels 100001 4 4` returned exit code `1` with empty stdout (fails closed).

### 3.2 Final Verdict

**Verdict: `ACCEPT` (sound for all $K \ge 1$).**

Claim **H0** is mathematically sound: for every instance over the canonical alphabet ($c_i \in \{2\} \cup \{5, 10, \dots, 100\}$) with $W = 100, L = 3$, every threshold $3 \le H \le 5$, every aggregate charge $0 \le C \le H$ (in particular $H = C = 4$), and **every** cap $K \ge 1$, the Round 7 reservation DP algorithm returns a valid global lower bound on the exact optimum of `start_here.md` §2. No soundness gap or counterexample exists.

**Non-blocking implementation boundary notes for future runs of `levels.cpp`:**
1. `levels.cpp` line 70 explicitly enforces `1 <= n <= 300,000`, `1 <= K <= 100,000`, `3 <= H <= 5`, `3 <= C <= H`, and the canonical alphabet (failing closed with exit code 1 outside these bounds).
2. If line 70 is ever edited to run $K > 100{,}000$, widen `int(slots.size())` and `64 * (width + 8)` in `Layer(int width)` (line 19) to `size_t` before approaching $K = 16{,}777{,}207$ to avoid 32-bit signed `int` overflow; do not raise $H$ above $6$ without widening the 7-bit slot fields (since $\lfloor 699 / 5 \rfloor = 139 \ge 128$ at $H = 7$).
