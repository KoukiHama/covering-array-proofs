# Twenty tests are necessary and sufficient for 26 binary factors at strength three

**Claim.** $\operatorname{CAN}(3,26,2)=20$, using the [smaller covering-array bounds](../../../../../../SOURCES.md) stated below. The [upper bound](../data/upper26.txt) is a projection of a known construction by Christopher Smolen. Its [attribution and reconstruction](../data/README.md) are included. The proof below concerns the lower bound.

From the repository root run `python3 verify.py --columns 26`. Add `--direct` to check the graph comparisons by literal triple tests and `--second` to repeat the extension decisions with a second algorithm. A successful run checks 20,800 interactions of the witness, generates the finite lists, rules out all [27 cases](CASES.md) and rechecks the 18-row lemma. Interruptions or cutoffs leave the computation incomplete.

## 1. Setup and shared constraints

Suppose there are 19 rows. Complement each column to have fewer ones than zeros. On either side of one column the other 25 form a strength-two binary array. Even 19 columns on at most seven rows are impossible by the [slicing bound](../../../21-columns/marked-extension/certificates/ROBUST.md). Thus every column has weight eight or nine. Write $k=26$ and let $h$ count the weight-eight (short) columns. All $h=0,\ldots,26$ must be considered.

Use Sections 1–5 of the [projection argument](../../../27-columns/projection/certificates/PROJECTION.md) with k substituted throughout. In particular the notation P, T, R, O, U, Z, L, D, X, B and H is shared. The trace and squared norm inequalities are unchanged with the new dimension. The row-support kernel of degree two follows from exactly the same product-of-differences construction as degree one. These reductions use the following facts.

1. A two-column cell has at least two points. If it has exactly two, each adjacent cell has at least seven. Orient the other 24 columns to read 01 on the two points. On either neighbor their restrictions must be an antichain, since each pair must realize 01 and 10 there. On six points the maximum is 20. Thus in a short side every other column splits the eight rows as 3+5 or 4+4.
2. For r chosen rows and j columns constant on them, deleting all but one chosen row in those columns preserves every triple. The agreement caps for $r=1,2,3,4,5,6,\ldots,11$ are $k,20,16,14,12,11,\ldots,11$. The cap 20 uses the [18-row exclusion](../../../21-columns/marked-extension/certificates/ROBUST.md). The smaller bounds on 14–17 rows are external inputs. Negative or infeasible choices contribute zero.
3. For q unbalanced cuts in a short side the intersecting three-sets forbid at least the size of the 4-shadow of the first q five-sets in colex order, by Kruskal–Katona. The complementary halves cannot both be forbidden. Testing $25\le q+35-|\partial_4\mathcal C_q|$ over $0\le q\le25$ gives $q\le6$. Thus the total over short anchors is at most $6h$. Here **all** values 0 through 6 are allowed.

The [arithmetic checker](../experiments/recount26.py) loads the shared checker in isolation and changes the column count and the singleton cap before generating any rows. Each inequality used below follows by counting actual subsets of an assumed array, so no assumption of balance or symmetry is imposed on that array.

## 2. Row incidences

Let $N_g=O(1,k,g)$ count rows with g ones. Count short 1-incidences on these rows by $E_g$. Then $\sum_g E_g=8h$, and each such row contributes between $\max(0,g+h-k)$ and $\min(g,h)$. Let $H_{g,j,m}$ count ordered row pairs, with first degree g, j agreements and m common ones. The reverse starts at degree $2m+k-j-g$. The following sums are over j and m.
$$
 \sum H=18N_g,\qquad \sum m H=8gN_g-E_g,\qquad
 \sum (j-m)H=[9(k-g)+h]N_g-E_g .
$$
For the second identity count other ones on each column through the first row. For zeroes the short columns with a zero on this row contribute one extra each. Forgetting g counts each unordered pair twice.

Let $I(g,d,l,s)$ count incidences of a row of degree g in an s-point cell of d columns with l ones, for d=2 and 3. Its mass over s is $\binom gl\binom{k-g}{d-l}N_g$. Weighting instead by $s-1$ gives $\sum_{j,m}\binom ml\binom{j-m}{d-l}H_{g,j,m}$ by choosing a second row in the cell. Summing over g is s times the number of such cells in P or T. In a two-column cell, summing $g-l$ over incidences counts the third columns with a one there. This total is available directly from T.

Also count W with a two-column parent of type $(l,s)$, a specified third bit u on the incident row and a resulting child size v. Its total over g is v times the corresponding number of marked cells in T. Summing over child sizes gives $g-l$ or $k-2-g+l$ times I for the parent according to u=1 or u=0. Summing over eligible parent cells given a child with l′ ones gives $l′$ or $3-l′$ times I for that child.

## 3. All short-side possibilities

Fix an eight-point side. Take the smaller part for a 3+5 cut and the part omitting the last point for a 4+4 cut. Three-sets must pairwise intersect. A balanced cut is available exactly when every three-set meets both halves. Two distinct balanced cuts are mutually compatible. A labelled family is specified by two masks over the 56 three-sets and 35 balanced cuts, each in increasing bit-mask order.

The [catalogue](cuts8.txt) gives the masks, orbit size and stabilizer size. The [auditor](../src/short_audit.cpp) obtains the full number of labelled families by summing binomial coefficients for the compatible balanced choices over all labelled intersecting three-set families. It checks each entry, all $8!$ permutation images, orbit sizes and distinct canonical forms. Equality of the total mass to the independent count proves exhaustiveness. There are 218,192,464 families in 6,704 orbits. The orbit counts by q from 0 through 6 are 5,563, 1,051, 82, 5, 1, 1, 1.

For each collection record q, the multiset of four cell sizes for every pair of cuts, and for each r-subset of the side let j be one plus the number of cuts constant there. The j counts match L(r,j,8) when summed over the h short columns. Count each pair projection in P once per short endpoint with an unbalanced split for the q sum. Matching the four sizes uses T with a distinguished short column, taking its four cells with the marked bit equal to one. Equal features may be merged. The version used in the certificate has 3,404 feature vectors.

For $Y(r,j,s)$, at each such r-subset count the constant cuts whose containing part has size s. Each is an occurrence counted by Z(r,s,j), or, for r=2, by B(j,s,1)+B(j,s,2). It occurs twice only when **both** involved columns are short and both have bit one on the subset. Give these duplicates a separate nonnegative variable S8dbl, denoted here by Q. Thus $Y-Q$ is at most the stated count, $2Q\le Y$, and for pairs $Q\le B(j,s,2)$. Summing Q over j gives $\binom sr P(8,8,s)$. The verifier generates these constraints for the j values that occur in at least one listed vector. Where no corresponding incidence is possible the true duplicate count is zero.

## 4. Oriented agreements

Fix a row pair with j agreements, of which m are common ones. Let $O_{jm}=O(2,j,m)$. For a bit v write $n_1=m,\ n_0=j-m$. Count the following over such row pairs.

* SE(j,m,v) counts agreeing short columns with bit v. On each pair there are between $\max(0,n_v+h-k)$ and $\min(n_v,h)$. Forgetting m gives $L(2,j,11-3v)$ whenever j is positive.
* AB(j,m,l,s) counts choices of two agreeing columns with l ones on these rows whose common cell has size s. Its sum over s is $\binom m l\binom{j-m}{2-l}O_{jm}$. Its sum over m is B(j,s,l). The possible sizes are read directly from P. A cell with s=2 is possible only at j=2.
* AD(j,m,i,a) counts a choice of third row with i agreements remaining, of which a are ones. Summing over m,a yields D(2,j,i). Summing over j,m yields $3O(3,i,a)$ since a triple has three choices of its distinguished pair. Write $u_1=a,u_0=i-a$.

Count the remaining agreements in a third row, individually and then in pairs. The following sums are over i,a.
$$
\begin{split}
 \sum AD &=17O_{jm},\\
 \sum u_v AD &=(8-v)n_v O_{jm}+(1-2v)SE(j,m,v),\\
 \sum\binom a l\binom{i-a}{2-l}AD
    &=\sum_s(s-2)AB(j,m,l,s).
\end{split}
$$
A short agreeing zero has one additional available row, while a short one has one fewer. Each three-point cell has its own private third row on which exactly the two defining columns continue to agree. Therefore $AD(j,m,2,l)\ge AB(j,m,l,3)$ when the right side exists.

Finally the sum of $(m-l)AB(j,m,l,s)$ over j,m counts the choices of an additional common one. It equals the sum over triple cells with a distinguished bit one, parent size s and l other ones, weighted by the number of pairs in that child. Weighting SE(j,m,v) by $\binom{m-v}l\binom{j-m-(1-v)}{2-l}$ and summing counts two other agreements with l ones. This equals the analogous sum over triple cells with a distinguished **short** column of bit v.

Fix a short column A and two rows in its 1 side. For each other column B on which the rows agree, record the bit v on that column and the size s of the joint cell, along with j and m. Let SY count such incidences. When h is at least two let J2 count the pairs of rows agreeing in both short 1 sides by j, m and s, with the short columns unordered. The sum over s of SY for each v is the short 1 incidence total SE times j−m or m−1, respectively. The sum over v and m equals the Y count of size-s cells in the cut table for this j. The sum of J2 over m likewise gives the corresponding duplicate count. If this Y count is identically zero, no duplicate is possible.

At v=0 no pair of columns is counted twice. At v=1 exactly the short-short incidences J2 are counted twice. Thus SY is at most AB of the specified orientation and size plus J2 when applicable, and twice J2 is at most SY. More generally on one row pair with u short 1-agreements, twice the J2 total over sizes is $u(u-1)\le(\min(h,m)-1)u$. Sum this over pairs with the given j,m. To check the marginal total for each s and v, sum the number of ways to choose two rows in the indicated cell of each two-column type. To check its first moment with multiplier m−1−v, distinguish an additional 1-agreement and count the two rows in the corresponding three-column cell. Count A,B as ordered for SY and unordered for J2.

## 5. High-incidence profiles

Call a pair of agreeing columns an edge when their common cell on the two chosen rows has size three. Its third row is private. On the agreeing columns it coincides with the anchors exactly at the endpoints, since every other column must split this cell. For clarity q below is the number of **marked edges**, independent of the short-side count in Section 3.

Follow [Section 6 of the shared proof](../../../27-columns/projection/certificates/PROJECTION.md#6-incidence-profiles-for-the-last-three-cases). The [mark graphs](marks19.txt) have 11, 26 and 68 isomorphism classes for four, five and six edges. The labelled totals on $2q$ vertices are respectively 20,475, 1,221,759 and 90,858,768. Recomputing the automorphism orders, checking distinctness and comparing with $\binom{\binom{2q}{2}}{q}$ certifies the lists.

The [profile generator](../../../27-columns/projection/src/flags19.cpp) now allows up to two short columns for **both** five and six marks, giving 22,947 and 13,182 profiles. There are no full endpoint sets or further prefixes reaching width 11 for five marks or width 10 for six marks. If the endpoints alone exceed a threshold, they are still tested. At $h=0$ retain the zero-short profiles for five marks. At $h=1,2$ use six marks, dropping profiles with more than h short columns. In each case every actual pair over the mark threshold has a full profile, independent of which edges were initially marked. No pair contributes twice.

Group row pairs by j agreements and m one-agreements. In each group allocate F counts to pairs with t at least six for positive h, or five for h zero, where t is the count of three-point cells containing the pair in a projection onto two columns. Each recorded signature supplies t, numbers of short 1 and short 0 agreements, counts of other rows by the number of surviving agreements, and all sizes and orientations of the two-column cells. Subtracting these contributions leaves nonnegative totals in O, SE, AD summed over orientations, and AB. For SE use the additional bound of at most min(h, available agreements of that orientation) on each remaining row pair. For AD with exactly two surviving agreements of specified orientation the recorded three-point cells already force that many distinct third rows. Each remaining pair has t at most five for positive h, or four for h zero. The next section supplies two additional upper bounds for the entire group. The tags in the files are Fmassm, FBm, FDm, Ftcap, FSlo, FShi, FApriv and limit_m.

At h = 1 or 2 every cut table with six unbalanced cuts has exactly one pair of rows having seven agreements, and its six cells formed with the anchor all have size three. Both facts are checked from the actual features. Each such pair is among the six-edge profiles. Its number of possible short anchors equals its number of short 1 agreements. This bounds the total multiplicity of these cut tables (FSforced). This is a one-sided inequality.

## 6. Two local extension bounds

| Hypothesis | If this many edges occur | Minimum width j | Short budget | Full records | Extensions to 26 |
|---|---|---:|---:|---:|---:|
| $h\le2$ | at least five | 8 | 2 | 3,389 | 0 |
| $h=0$ | exactly four | 9 | 0 | 9,938 | 0 |

The first row implies a cap of four edges for $j\ge8,\ h\le2$. In the second row all larger edge counts have therefore already been excluded, giving a cap of three for $j\ge9,\ h=0$. For each group $(j,m)$ the `limit_m` inequality bounds the sum of the three size-three AB counts by this cap times $O_{jm}$.

### Generation of all relevant prefixes

Take H to be **all** j agreeing columns, oriented 11 on the two anchors. [marks19.cpp](../src/marks19.cpp) fixes the two anchors and the incidence rows of the q selected edges. As for profiles it assigns all endpoint columns, then the others. The free bits are enumerated with the weight, short-budget, pair-cell and triple conditions. For marked edges the free supports must be disjoint. For a future column a possible free assignment must split every preceding pair cell together with its fixed bits. An empty domain is fatal only for a mandatory column. The program records every eligible prefix, including prefixes admitting further extension. In the four-mark run it saves only prefixes with exactly four edges. In the five-mark run extra edges are allowed.

To see why the order tests are safe, among equivalent assignments maximize the sequence of free-column masks, read as integers with higher bits first. Permutations of the free rows are allowed. Adjacent free rows still tied on the assigned prefix must therefore have their first difference with the higher bit set. Two endpoints exchangeable by a transposition preserving the graph may also be swapped, permuting their marked incidence rows accordingly. The earlier free mask must be at least the later one. The same reasoning covers the unmarked columns. These permutations preserve the full feasibility problem. All endpoints fit within 10 or 8 columns respectively. No prefix reaches width 11 for five marks or 16 for four. A wider prefix could be restricted to the cutoff retaining all marked endpoints, so the limits are safe.

After assigning H, the 17 rows apart from the anchors are recorded as binary words. The [record writer](../src/marks_catalog.hpp) first sorts columns by weight, frequencies of row weights on the support and intersections grouped by column weight. For ties it compares the numbers of ones in ordered prefix classes of the remaining rows. It recurs on every maximizer, then takes the lexicographically smallest full sorted row list. Every step uses invariants or a simultaneous permutation of rows and columns. Equality of the final full records witnesses isomorphism. Even a failure to identify some isomorphic copies only duplicates work.

### Extension decisions

For each H, every remaining column differs on the two selected rows. Fix those bits to 01 by complementing. Allow weights 9 and 10, and also 8 and 11 under the two-short budget. Require both levels in every two-column cell of H. Test two new columns by collecting the literals of H present in each of their four cells, using a low-nine and high-ten row lookup. Every one of the four must witness both literals of each column of H. Generate color classes that are independent in this graph, as for the [18-row search](../../../21-columns/marked-extension/certificates/ROBUST.md). For a chosen vertex and each possible next vertex check all triples with earlier selected vertices. The code rechecks any hit over all triples. All decision runs here have no node limit.

The LINK_SHORT version of [link19.cpp](../src/link19.cpp) sets a budget of at most two short columns **including** the fixed part. It enumerates all unequal high bits up to complementation, tests every pair for the minimum size and adjacency condition, and prunes a prospective short column if the fixed part already forces more than six 3+5 splits. For a node needing more columns than the remaining short budget, set aside all short candidates and account for at most the budget many. Color the other candidates greedily. The set-aside vertices are retained in the descendants. A solution exceeding this cardinality bound must use one of the remaining pivots. Once the remaining need does not exceed the quota, use ordinary coloring. No other balance requirement is imposed.

### Separate extension algorithm

The catalog files with 9,938 and 3,389 records are shared with the primary computation. Their SHA-256 digests are checked by [second26.py](../experiments/second26.py). The second extension algorithm in [relink19.cpp](../src/relink19.cpp) is separate. It uses the first two bit positions for the anchors. It tries every prospective column with eight or nine ones that distinguishes the anchors, using the smaller side as ones. The number of short factors in H determines the budget outside H. With zero budget try only those with nine ones. Test all pairs in H for complete triple coverage together with each candidate, and use the plain triple check with every column of H for each graph edge. The search omits the first checker's two-point neighboring-cell filter, six-unbalanced-cut filter and incompatibility of two short vertices at a remaining budget of one. That produces a supergraph.

At a search node with r columns still required and a short budget of b, at least r−b of them must be ordinary. If r>b and r>1, color the ordinary candidates greedily using independent sets with positive color indices. Process all ordinary vertices with index at least r−b in reverse color order. Any possible solution has such a vertex. On selecting the first such vertex occurring in a solution, the other vertices remain in the unprocessed set. Intersect the set with its neighbors and retain only vertices covering every triple with the new vertex and a previously selected one. No short vertex is selected in this part of the search, so b remains fixed. If r≤b or r=1, one or two columns remain. Test them directly, requiring adjacency and complete triples with every earlier selection for a pair. At b=0 there were no short vertices to begin with. All these rules allow the full number of short factors, without requiring their use.

The two algorithms share the generation of H. They differ in the graph tests, the pruning and the recursion. Both must recover a 19-row, 22-column positive control. The second driver checks that witness by literal triples and checks every input index, graph size, cutoff and decision against the first log. This comparison does not replace the orbit and ordering arguments above.

## 7. Integer contradiction and conclusion

Use [Section 7 of the shared proof](../../../27-columns/projection/certificates/PROJECTION.md#7-the-exact-contradiction) with k = 26. The [integer combinations](p26) are fixed. Additional upper inequalities are `exception`, `Ehi`, `S8Y`, `dbl1`, `dbl2`, `SEa`, `SYcan`, `SYtwice`, `SYshort`, `limit_m`, `FShi` and `FSforced`. The additional lower inequalities are `SEb`, `Elo`, `ADpriv`, `Fmassm`, `FBm`, `FDm`, `Ftcap`, `FSlo` and `FApriv`. The additional identities may be used in either direction.

Write $n_r=\binom{19}{r}$ and $p=\binom{k}{2}$. The new upper bounds follow by forgetting all restrictions on the counted choices.

| Count | Upper bound |
|---|---|
| E, SE | $19k,\ kn_2$ |
| AB, AD | $n_2p,\ 3n_3$ |
| I, W | $19\binom{k}{d},\ 57\binom{k}{3}$ |
| S8, S8dbl | $k,\ n_r p$ |
| SY, J2 | $n_2 k(k-1),\ n_2p$ |

For each case the checker reconstructs the weighted sum $v x\le b$. If $M_i$ bounds count $x_i$, then $v x\ge\sum_{v_i<0}v_i M_i$. Subtracting b from that lower bound yields a positive integer for [every case](CASES.md), using 98,218 nonzero multipliers altogether. For example at $h=0$ there are 17,919 multipliers, all final coefficients are nonnegative and the right side is −1,000,000,398,808.

There can be no such 19-row array. Any smaller array could be padded to 19 by repeating a row. The 20-row witness proves the matching upper bound. Projection and the original 28-column witness also give 20 for 27 and 28 columns, consistent with the separate 27-column calculation and Tao's result at 28. A smaller number of columns requires a separate argument.
