# Global optimality certificate for the canonical Santa instance

**Theorem (H9, accepted in D14).** The minimum cost is **10,245,623,436 minutes**.
The partition `data/ub_a2b.json` attains it. The proof covers every group
count and every interleaving of groups. It makes no uniqueness claim.

The instance consists of the $n=300{,}000$ ordered sizes $a_0,\ldots,a_{n-1}$
in `data/santas_list_capacities.json`. Each size is 2 or a positive multiple
of 5 at most 100. A feasible partition $P$ assigns each index exactly once
to a nonempty group of total size at most 100. Its cost is

$$
F(P)=\sum_{G\in P}(4+\max G).
$$

The independent checker verified coverage, capacity and cost for the
68,247 groups of the witness $U$, giving $F(U)=10{,}245{,}623{,}436$.
It remains to prove the lower bound.
Let $M$ be the least price stored at the end of the calculation below
($+\infty$ for an empty table), and $J_0$ its final paid ceiling. We prove

$$
\boxed{\displaystyle F(P)\ \ge\ F(U)+\min\{J_0+1,M\}}
\qquad\text{for every feasible }P.
$$

The `split20000` calculation and its full replay give $J_0=M=0$.
The key to the bound is to cover a path that leaves the search by
representing its **last return** at a price no higher than its real price.
A path that ends outside is covered by the other term, $J_0+1$.

## 1. Prices at cuts

Scan indices from $n-1$ to 0. Cut $i$ is reached **after** processing item
$i$, so the processed suffix is $[i,n)$. Cut $n$ is the empty start.
A later cut in the scan has a smaller index. Write

$$
\begin{aligned}
B_i(P)&=\#\{G\in P:\max G\ge i\}, &
S_i&=\sum_{j=i}^{n-1}a_j, &
V_i&=\lceil S_i/100\rceil,\\
s_i&=100V_i-S_i, &
r_i&=V_i-V_{i+1}, &
b_i&=B_i(U)-V_i .
\end{aligned}
$$

For $i<n$ the volume slack satisfies $0\le s_i<100$ and the rise
$r_i$ is zero or one. At the empty cut all counts and volumes are
zero. Every partition has $B_i(P)\ge V_i$ by capacity.
Open a group on seeing its largest index. Its contribution to the
sum of opened-group counts, weighted by $u_0=4$ and $u_i=1$ for $i>0$,
is exactly $4+\max G$. Thus with $e_i=B_i(P)-V_i$,

$$
d_n=0,\qquad d_i=d_{i+1}+u_i(e_i-b_i),\qquad d_0=F(P)-F(U).
$$

We call $e_i$ the excess and $d_i$ the price. The same price recursion
will be used for continuations starting from an artificial state.

## 2. Representing every partition

An ordinary item has size divisible by five. For items of size 2
(“twos”), buy a reservation whenever a two has no outstanding credit.
A pair reservation of size 5 covers two twos. A packet of size 10
covers five. Both include the current item. The next one or four twos
go to that reservation even across intervening ordinary items.
Unused credit at the end is
allowed. A reservation is placed in one group, as a single item, at
the index of its first two.

**Reduction.** In any group of $P$ with $t=5q+r$ twos, $0\le r<5$,
the ordinary items leave a multiple of five at least $2t$. Allocate
$q$ reservations of size 10. For $r\in\{1,2\}$ add one of size 5.
For $r\in\{3,4\}$ add one more of size 10. Together these
reservations consume $5\lceil 2t/5\rceil$ and
fit. Keep the ordinary items in place. Order the reservations by
decreasing **original** group maximum. Feed the twos in descending
index order into this list, exhausting each reservation before the next.

For every two at index $i$, the reservations of groups with old maximum
at least $i$ can cover all twos seen through $i$, by the original
assignment. They come first in the list. Thus the new group of this
two has old maximum at least $i$. Discard unused reservations and empty
groups. No surviving maximum increases. Opening each group at its new
maximum gives a physical reservation path $\pi$ with no larger $B_i$
at any cut. In particular $d_0(\pi)\le F(P)-F(U)$.

### State and transitions

A key at cut $i$ is $(e,c,R)$, with excess $e$, outstanding credit
$c\in\{0,1,2,3,4\}$ and a sorted multiset $R$. Each positive residual
capacity of an open group contributes one room to $R$, measured in
**units of five**. The empty key has $e=c=0$, no rooms and price 0.
On step $i$ from cut $i+1$ the choices are

| Item | Room units consumed $x$ | New credit |
|---|---:|---:|
| Ordinary | $a_i/5$ | unchanged |
| Two with $c>0$ | none, already assigned | $c-1$ |
| Uncovered two, buy a pair | 1 | 1 |
| Uncovered two, buy a packet of five | 2 | 4 |

For a positive $x$ one may subtract $x$ from any room of size at least
$x$, or open a group and insert room $20-x$. Omit zero rooms. Equal
rooms give identical choices. Set $e_i=e_{i+1}-r_i$ plus one if a
group opened. Charge $u_i(e_i-b_i)$ using the **new** excess.
There is no final restriction on credit, rooms or group count.

Let $w$ count pair purchases. Each wastes one unit of capacity in
the original size units. The free capacity of opened groups satisfies

$$
5\sum_{y\in R}y+2c+w=100e+s_i. \tag{1}
$$

Indeed it consists of unreserved room, prepaid twos and pair waste.
The identity starts at zero. Each transition changes both sides by
$-a_i$ plus 100 for an opening. A state is **clean** if $w=0$ and
**paid** if $w>0$. The key determines $w$ by (1). A path can change
class only from clean to paid. In particular, at a cut with $s_i=0$
a paid state must have $e\ge1$.

We also allow artificial states whose rooms may exceed the physical
group size, with nonnegative $w$ defined by (1). Their continuations
use the same transitions. These still increase $w$ by one for a pair
and leave it unchanged otherwise. Any legal placement has $e\ge0$
by (1) and $s_i<100$. A covered two needs no record of its destination
because its entire capacity was charged at reservation time.

## 3. The two ceilings and the tests for a future exit

The clean ceiling $C$ uses $A=36$. Compute in **increasing** index order

$$
p_0=C_0=0,\qquad
p_{i+1}=\max(0,p_i+4b_i-1),\qquad
C_{i+1}=\max\{A,\min(80,18+\lfloor p_{i+1}/5\rfloor)\}.
$$

In scan order $C_i\le C_{i+1}+1$ since $p_i\le p_{i+1}+1$.
The paid ceiling starts at $J_n=C_n$. Define $g_i=1$ when $8$ divides
$i$ (including zero), and $g_i=0$ otherwise. Step $i$ may lower the
provisional value $\widehat J_i=\min(C_i,J_{i+1}+g_i)$, so

$$
J_i\le C_i,\qquad J_i\le J_{i+1}+g_i.
$$

Use $\Theta_i=C_i$ on a clean path at cut $i$ and $\Theta_i=J_i$
on a paid one. A path is inside when $d_i\le\Theta_i$. In particular a
first pair purchase can cause an exit even if the price stays below
$C_i$. The nonincreasing ceiling of the earlier single-ceiling method
was a sufficient special case. **Both ceilings here can rise.** The
proof uses the actual $C_i$ and the possible growth $g_i$ of $J_i$.

### Lookahead inequalities

For every nonnegative excess argument $e$, set $h_0(e)=A$ and $f_0(e)=0$.
For $1\le i<n$ put $j=i-1$ and define

$$
\begin{aligned}
t&=\max(0,e-r_j), & t'&=\max(t,\mathbf{1}_{s_j=0}),\\
h_i(e)&=\max\{A-C_i,\ u_j(t-b_j)+h_j(t)\},\\
f_i(e)&=\max\{0,\ u_j(t'-b_j)-g_j+f_j(t')\}.
\end{aligned}
$$

**Both functions are nondecreasing in $e$.** The base functions are
constant. The projections $t,t'$ are nondecreasing, the charge has
positive slope, and addition of the previous nondecreasing function
and taking a maximum with a constant preserve this order.

For every continuation from cut $i$ with excess at least $e$,

$$
\begin{aligned}
d_i+h_i(e)&\le A+\max_{0\le m\le i}(d_m-C_m) &&\text{in either class},\\
d_i+f_i(e)-J_i&\le \max_{0\le m\le i}(d_m-J_m) &&\text{if paid}.
\end{aligned} \tag{2}
$$

At cut zero these are equalities. For the induction step the next excess
is at least $t$, and at least $t'$ if paid by (1). This lower-bounds
the next charge in the respective recurrence. For $h$, the term
$A-C_i$ accounts for the current cut. The other term follows by
induction at $j$ since $d_i+u_j(t-b_j)\le d_j$. For $f$, the current
term gives $d_i-J_i$. For the other term use

$$
d_i+u_j(t'-b_j)-g_j-J_i\le d_j-J_j
$$

because $J_j\le J_i+g_j$, then apply induction at $j$ in the paid class.

The search requires $d_i+h_i(e_i)\le A$ for both classes and
$d_i+f_i(e_i)\le J_i$ for paid states. **If a currently inside state
fails a test, every continuation must exit at a strictly later cut.**
For $h$, (2) forces $d_m>C_m\ge\Theta_m$ somewhere. For $f$ it forces
$d_m>J_m$ while the path remains paid. Neither violation can be at
$i$ itself. Any continuation ending inside must therefore return
after that exit. This is why a price test can safely discard an
inside state even though its current price alone would pass.

## 4. Generating one layer

Starting with the empty state at $n$, expand the retained keys at
$i+1$ by the transitions in Section 2 and the reductions below.
Independently insert the return states described next. Apply the $h$ test to both
sources, keeping the lowest price for each key. Finally select $J_i$
and apply the paid test. The result is the table at cut $i$.

### Return states

A return is a step from $d_{i+1}>\Theta_{i+1}$ to $d_i\le\Theta_i$.
Along a legal path $\Theta_i\le\Theta_{i+1}+1$, including a change
from clean to paid. By integrality,

$$
u_i(e_i-b_i)=d_i-d_{i+1}\le\Theta_i-\Theta_{i+1}-1\le0.
$$

Thus a return requires $e_i<b_i$ unless the active ceiling rises.
Generate every $0\le e<b_i$, and **also $e=b_i$ when
$C_i>C_{i+1}$ or $g_i=1$**. This includes all possible zero-charge
returns, even before $J_i$ is chosen. For each such post-step excess
and every $c=0,\ldots,4$ set $T=100e+s_i-2c$ and $q=u_i(e-b_i)$.
Insert these candidate states, called seeds, with the indicated
single room, omitting a zero room.

| Class at $i$ | Condition | Room units | Seed price |
|---|---|---:|---:|
| Clean | $T\ge0$ and $5\mid T$ | $T/5$ | $C_{i+1}+1+q$ |
| Paid | $T>0$ | $\lfloor(T-1)/5\rfloor$ | $J_{i+1}+1+q$ |

A clean return has a clean predecessor. A paid return may have
either predecessor, whose ceiling is at least $J_{i+1}$. Hence the
corresponding seed costs at most $d_i$ in each case. Equation (1)
gives $T=5\sum R+w$. The clean slot holds exactly the real total
room. The paid slot holds at least the real total since $w\ge1$,
with new waste in $\{1,\ldots,5\}$. A positive multiple of five
allows **both** seeds. All future contents of the old rooms fit in
the combined slot. The credit, excess and class are reproduced, and
following the same future reservation choices preserves the classes.
Some seeds may have no physical history. The proof needs only the
one corresponding to a path's last return.

### Selecting the paid ceiling

The number $K_i$ is 20,000 for $16000\le i<n$, 200,000 for
$1173\le i<16000$, and 1,000,000 for $0\le i<1173$. Among distinct
paid keys after the $h$ test, count scores $d+f_i(e)$ at most
$\widehat J_i$. If there are more than $K_i$, take the $(K_i+1)$-st
smallest such score $v$, counting ties, and set $J_i=v-1$.
Otherwise set $J_i=\widehat J_i$. Retain **every** paid key with
score at most $J_i$ and all surviving clean keys. No tie at $v$
is partially retained.

This construction uses only the **previous** $J_{i+1}$ for seeds.
We may fix the entire sequence of realized ceilings after the run.
With that sequence supplied in advance the same layers would result
by induction, since the ranking only selects the threshold. A rank
cut therefore obeys exactly the paid test in (2). If a path is
already outside the newly selected ceiling, its next return is
covered by the seed rule. If it is still inside but fails the test,
(2) forces the later exit.

### Reductions and finite storage

For a continuation that stays inside, each reduction preserves a
continuation in the same classes at no greater price at every remaining
cut. Here and below a continuation may first be specified without
storage limits, then represented one step at a time.

1. **Equal keys and dominance.** Future decisions depend only on
   $(e,c,R)$ and the remaining input. A cheaper copy can follow the
   same choices. Within the same $(e,c)$, the search may skip a key
   if another stored key of no higher price replaces two rooms by
   their sum (the lookup tests sums at most 19). That room can receive
   both sets of future contents. Total room and hence waste are
   unchanged. A chain of such replacements terminates because the
   number of rooms strictly decreases.
2. **Exact fill.** Fix the choice of $x$, including the reservation
   type. If a room of size $x$ exists, take it. If the continuation
   would have used a larger room $y$, that room can now hold the
   future contents of both old residuals, of total size at most
   $(y-x)+x=y$. If it would have opened a group, the two sets of
   future contents total at most $(20-x)+x=20$. Defer the opening
   until the first such placement or omit it if there is none.
   Reserved twos accompany their reservation. The credit and pair
   choices at every step are unchanged. Until a deferred opening,
   excess is one smaller, still nonnegative by (1), and thereafter
   equal. No charge increases. Monotonicity of **both** $h$ and $f$
   ensures that the lower excess cannot worsen either score.
3. **Full room array.** When opening would insert a positive residual
   into an array of $D=23$ rooms, replace the two smallest old rooms by
   their sum first. This creates a relaxed state even without an
   existing dominating key. It preserves total room and can carry all
   planned contents. Its use is counted as a merge.
4. **Excess limit.** The code stores $0\le e\le E=14$ and evaluates
   the lookaheads through $E+1=15$. At a step let $t=e_{i+1}-r_i$.
   If $t\ge0$ and even the price at $t$ fails the $h$ test, monotonicity
   rules out an inside continuation opening at $t+1$ as well. When
   $t=-1$ only an opening is possible by (1), and it is tested.
   An opening at 15 passing the $h$ test after the reductions would
   increment `dropped_E`. Seeds need at most $\max b_i=4$ here.
   Consequently, if every block has zero omissions, the search can
   carry any required representative. There is no assumption
   that the original partition respects either storage limit.

## 5. Proof of the bound

Fix any feasible partition and its physical reservation path $\pi$
from Section 2. Use the realized ceilings throughout.

**Outside at the end.** If $d_0(\pi)>\Theta_0(\pi)$, integrality
gives $d_0(\pi)\ge J_0+1$ for a paid path. For a clean path it gives
$d_0(\pi)\ge C_0+1\ge J_0+1$. Thus the single fallback $J_0+1$ covers
both classes, even when $J_0<C_0$.

**Inside at the end.** Let $k$ be the largest index such that
$d_m(\pi)\le\Theta_m(\pi)$ for every $0\le m\le k$. If $k=n$, start
at the empty state. Otherwise step $k$ is the last return. The
corresponding seed admits a continuation to zero in the same classes
at no higher prices. It passes (2) because that continuation stays
inside. A cheaper copy of its key works equally well.

Induct downwards from $k$. At each cut there is a retained state
admitting an inside continuation with terminal price at most
$d_0(\pi)$. Given such a state, follow any dominance replacements,
then the continuation's next item and reservation choice, making the
exact-fill exchange or room merge if applicable. The reductions
preserve an inside continuation, so (2) permits the successor.
The zero-omission checks ensure it can be represented. Minimization
at its key and the paid threshold preserve the invariant. This proves
$M\le d_0(\pi)$ at cut zero. No representation of the history before
the last return is needed.

In either case $\min\{J_0+1,M\}\le d_0(\pi)\le F(P)-F(U)$.
This proves the stated bound for a complete run with the verified
storage and arithmetic conditions.

## 6. Instantiation and conclusion

### Exact configuration

The complete replay used the A2e sources at
`ec49dde4e51dcacdf8253245fd828f48238c1fbf` on main
`0aa3448804f83fcac6fe2c7888f190ede6c7f9c4`. The build and driver
inside each job were

```sh
sh research/A2e/relax.sh -DSPLIT -DPRESSURE -DTAIL
LIMIT=20000 python research/A2e/split.py
```

`relax.sh` builds `slots.h` from `research/A2b/residual.h` with
the slot operations replaced by `research/A2e/seed.h`, then runs

```sh
clang++ -DSPLIT -DPRESSURE -DTAIL -std=c++17 -Wall -Wextra -O3 -DREENTRY -I/tmp research/A2e/road.cpp -o /tmp/road
```

Assertions are enabled. `FULL`, `PAIRS`, `STRESS` and `MERGE` are
undefined. `PRESSURE` itself enables the width merge. `KEEP`,
`GUARD`, `PRICED` and `OFFSET` are unset. The driver uses all
300,000 items at their original indices, $A=36$, $D=23$, $E=14$,
$g_i=\mathbf{1}_{8\mid i}$ and the three $K_i$ values in Section 4.
The thresholds at 16,000 and 1,173 change only the paid-state limit.
The driver stops at 16,000 for a checkpoint and then targets cut zero.

The author's first batch ran from cut 300,000 to cut 212,422 at
`c8ea827f25dcf5de83af2455436c64eb55223833` without `-DTAIL`.
Adding that flag changes $K_i$ only below 16,000. The remaining
batches used the schedule above. The lead's E007 replay used the
final build from the empty suffix throughout.

### Representation and numerical checks

- The search has $5(E+1)=75$ buckets indexed by $5e+c$ at each cut.
  Equation (1) bounds the sum of room units by
  $\lfloor(100\cdot14+99)/5\rfloor=299$. A 128-bit unsigned key stores
  23 sorted five-bit entries, with zero padding. A marker 31 holds
  the unique large room's place, with its value in the top 13 bits.
  A seed starts with at most one room. Placements only shrink it.
  Newly opened groups leave at most 19 units. A merge at width 23 joins the two
  smallest rooms, whose sum is at most $\lfloor2\cdot299/23\rfloor=26$.
  Hence a second marker is never needed. Hash collisions are resolved
  by full key equality.
- The witness has $\max b_i=4$. Pressure is at most $15n$.
  The lookaheads use excesses through 15, so an individual charge
  has magnitude at most 60 there. Prices retained after the $h$ test
  are at most 80. The minimum of zero, all retained prices and both
  ceilings decreases by at most 17 per step. A charge loses at most 16, seed
  prices start one above a preceding ceiling before the charge,
  and a cutoff subtracts one from a score with $f_i\ge0$.
  These bounds and at most $n$ lookahead terms of magnitude at most
  61 keep the finite scores well within signed 64-bit arithmetic.
  Even the cost of all singleton groups is below
  $n(n+3)$. Totals of state counts use 64-bit counters. The peak
  below bounds the number of rows before the next expansion.
  At most $2(23+1)$ choices per row and $2\cdot5\cdot5$ seeds
  per step give fewer than 68 million insertions into a new table,
  within the signed 32-bit row index range. Timing affects only
  checkpoint boundaries.
- Each checkpoint saves the next index, base limit, $J$, cutoff
  count and all keys and prices. Reload restores the full frontier.
  The CSV records successive blocks $[\text{lo},\text{hi})$, with
  each new `hi` equal to the previous `lo`. The comparison checks
  contiguous coverage from $n$ to zero and zero omissions in every
  block. The CSV alone does not contain the intermediate frontiers.

### Verified computation

The [author table](../../experiments/E-A2e/split20000.csv) and the
[lead's fresh replay](../../experiments/E007-a2e-replay/replay.log)
agree on the following values.

| Quantity | Value |
|---|---:|
| Retained states summed over cuts $n-1$ through 0 | 4,662,310,653 |
| Most retained states at one cut | 1,412,903 at cut 202,615 |
| Paid rank cutoffs | 22,824 |
| Two-smallest-room merges | 89 |
| Omitted width and excess transitions | 0 and 0 |
| Final `ceiling` ($J_0$) | 0 |
| Final `min_delta` ($\min\{J_0+1,M\}$) | 0 |

Since $J_0+1=1$, the reported zero must come from a stored price,
so $M=0$. By Section 5 every feasible $P$ costs at least
$10{,}245{,}623{,}436+\min\{1,0\}=10{,}245{,}623{,}436$.
The [verified witness](../../experiments/E-A2b-window/lead_validation.json)
attains equality. **This proves global optimality.**

This is a computer-assisted certificate. [G3](../G3/review.md) and
[A1e](../A1e/review.md) independently reviewed the argument and
implementation. E007 reproduced the computation using the same
implementation. Decision D14 accepted the result on that evidence.
There is no claim of formal verification in a proof assistant.

## 7. Reproduction and artifact identities

From the repository root, the following commands check the original
manifest and witness and replay the lower bound. The replay uses
`compute/run.sh` with the local image `santa-research-compute:1`,
one CPU, `MEM=2g`, networking disabled, a 300-second wall limit per
job and a soft 205-second solver CPU limit per batch. Use an empty
output directory writable by the container user.

```sh
shasum -a 256 -c experiments/E-A2e/SHA256SUMS
python3 -I validation/check.py data/santas_list_capacities.json data/ub_a2b.json
d=$(mktemp -d)
chmod 777 "$d"
sh research/A2e/replay.sh "$d"
```

The CSV files include timings and different block boundaries (302
author blocks and 303 replay blocks). `compare.py` checks the
mathematical results and aggregate counts independently of those
boundaries. The E007 CSV was retained outside Git. The digests below
use the actual bytes of both CSVs. The author digest ends in `f60b`,
as in the original manifest. The short suffix `0b1d` in E007's README
is a transcription error.

### Inputs and results

| Artifact | SHA-256 |
|---|---|
| `data/santas_list_capacities.json` | `1cd1b759724c427dc7e862612b41a649c463fb92ae15f810b9c856d7cc9f778f` |
| `data/ub_a2b.json` | `efd2339af17f74f3f326f7c6da53c34665ce0ec49683e6964cf617c331457ca4` |
| `validation/check.py` | `b3a5a7c591669f2383abcaf0ea72b8aaf2069384e900680daeeb2cb450d8f18d` |
| `experiments/E-A2b-window/lead_validation.json` | `8c60fbeeaad00a95339c0f34c55e376d011eae1b3c48453aa6907bc29ed99c02` |
| `experiments/E-A2e/check.json` | `8c60fbeeaad00a95339c0f34c55e376d011eae1b3c48453aa6907bc29ed99c02` |
| `experiments/E-A2e/split20000.csv` | `b740837e4a42e083fc0c04f099a2563796440cf4c084a403a127dd73ed1df60b` |
| `experiments/E-A2e/SHA256SUMS` | `0223217ea4b068171df1969fac12ea433bb42d43088722a3fbd11b94da1b21c5` |
| `experiments/E007-a2e-replay/replay.log` | `dc02646d621ef0bb1f6558f06070b2c3aa12efd3c947f2595c092402df051621` |
| `E007 split20000.csv (untracked)` | `b0c2268ee737c26a743a2d42523b4e14ee72282388e121e47047a79986de207e` |

### Final sources and review record

| Artifact | SHA-256 |
|---|---|
| `research/A2e/road.cpp` | `dfa5504c9e63a8ef3f928451baa4ee489ce8d6839cc2d7fc612371c693253c60` |
| `research/A2e/seed.h` | `6cc850b1c33f1718981bcc54acdec27dbf8d59474851ccd0bdb954e533ed4711` |
| `research/A2b/residual.h` | `c4aa6f1e73040cd042f043ebac8c31df631eb5d8553b9f5746739812a915895f` |
| `research/A2e/relax.sh` | `4ebac1a55636492375d503b31e6ee5dd04f51e5cceab8fce2046eb65d06a5f0c` |
| `research/A2e/split.py` | `559c5b422ae954fd17142c8d98b89a87f05cc64b6ea67605534bb38cb893af96` |
| `research/A2e/grid.py` | `bbde97f90e44aa989a960449588792b5f293eb1c34ce515f012af9b34da81273` |
| `research/A2c/rank.py` | `0e532ed5cf50b1580d2776c5270dd50d106236b563c11ae0b1b38dd1656b719d` |
| `research/A2e/split.sh` | `b8a597d125f77ef0ab65fd630c912c2c642c5356430a4223e2d85250a790c37f` |
| `research/A2e/run.sh` | `1dfcb2e90ad6dd2f5116cc7563f84c8425da1697106005e1401d053afce55f96` |
| `research/A2e/replay.sh` | `ea81811e8ee1283d65abb72e87d86ee7c9a0d87abb7eba1fe47c9dacd6017d27` |
| `research/A2e/compare.py` | `6a9fd50952e96b87aa1ce8e4fb42f8068882d02c4b334c37b7532372b1966e3d` |
| `compute/run.sh` | `cdffad9a256866da6be54e554c668f6782d6f65a284b815682fcc8ff8923b63a` |
| `research/A2/measure.py` | `222e36c6596df204886d2f3c23e16e5f3f08d23b1eaa4d7a4fff2258281f37ef` |
| `research/A2e/proof.md` | `f5a998483cdf3734ef3d1016c961f386bcf24fc1ad41cbaeee42bd36f704e491` |
| `research/G3/review.md` | `22450355795004eee343f6e3ade1caaa39d1038e71f62695e44912d72ea0c223` |
| `research/A1e/review.md` | `1678623ac83f85759e53c819b7f468e5c47415c5b72f19b7bebd63d5e20d020c` |

### Earlier versions used only for the first author batch at `c8ea827`

| Artifact | SHA-256 |
|---|---|
| `research/A2e/road.cpp` | `2c61f5d9455c2497e21e0dbbcbcf1f01b928b365d5606420093ff81a58eb4327` |
| `research/A2e/split.py` | `609167364416e92b58626f2fd42a132d9709bc4eb53710c3777396fc1f49af10` |
| `research/A2e/split.sh` | `e88397b92f99e47b51f6f2f9088b9e7f4a6eb179eccbc01aedb59d9e8aa16a0e` |
