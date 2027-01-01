# Twenty tests are necessary and sufficient for 27 binary factors at strength three

**Claim.** $\mathrm{CAN}(3,27,2)=20$. A strength-three binary covering array has all eight words in each choice of three columns. The [20-row witness](../data/upper27.txt) is the first 27 columns of [Christopher Smolen's published 28-column array](../data/README.md). Both direct projection and intersection of bit sets give $8\binom{27}{3}=23,400$ covered interactions.

Suppose 19 rows suffice. A smaller solution could also be padded to 19 by repeating rows. We partition by the number $h$ of columns with an eight-point side. For each of the 28 cases, counts taken from a putative array have to satisfy a family of linear inequalities. An integer combination of these inequalities contradicts bounds on the counts. Only the cases $h=0,1,2$ require the additional enumeration in Section 6. Section 7 works through a complete small certificate by hand.

This is a computer-assisted argument. It adapts Yiming Tao's [projection, trace and matching kernels for 28 factors](https://doi.org/10.5281/zenodo.25047109) and uses additional counts of how agreements change when a row is added. See the [method and source notes](../../../../../../SOURCES.md). The replay uses Python integers for every certificate operation.

## 1. Local restrictions

Write k = 27 and orient each column so its one-side is smaller. The [strength-two slicing argument](../../../21-columns/marked-extension/certificates/ROBUST.md) shows that every weight is 8 or 9. Every intersection cell of a pair of columns has size at least 2. A cell adjacent to a two-point cell has size at least seven. Indeed all other k−2 cuts split the two points. Orient these to 01. On the adjacent cell the restrictions are incomparable because both 10 and 01 must appear in the union of the two cells, and neither appears on the two points. An antichain on six points has size at most 20. The adjacency observation applies to both neighboring cells. In particular for two weight-9 columns the 11 intersection is in 2 through 7. With a weight-8 column it is in 3 through 5. Substitution shows that no cell has more than nine points.

In an eight-point side each of the 26 other cuts must be a 3+5 or a 4+4 split. Suppose q of them are 3+5. Their three-sets intersect pairwise. A balanced cut is forbidden when one of its halves is contained in a complementary five-set. No two such four-sets can be complements, since two disjoint three-sets would result. By the Kruskal–Katona shadow theorem, the number of forbidden cuts is at least the size of the 4-shadow of the first q five-sets in colex order. Thus
$$
26 \le q+35-|\partial_4 \mathcal C_q|.
$$
Testing q from 0 to 26 leaves 0, 1, 2, 3 or 6. For a weight-8 anchor the exceptional cuts are exactly the intersections of size other than four. Summing over all such anchors gives the `short` bound $6h$. This argument needs the exceptional value six.

## 2. Smaller array bounds

For $r$ selected row indices let $j$ count columns constant on these rows. Restrict to those columns and delete $r-1$ of the selected rows. All words in any selected triple are preserved. This gives a covering array on $20-r$ rows when $j\ge3$. Smaller $j$ already obeys the required upper bounds.

| Selected rows $r$ | Rows retained | Cap on $j$ | Basis |
|---:|---:|---:|---|
| 1 | 19 | 27 | Every column is constant on a singleton |
| 2 | 18 | 20 | [Included finite exclusion](../../../21-columns/marked-extension/certificates/ROBUST.md) |
| 3 | 17 | 16 | [Hiess and Kampel, Theorem 1](https://arxiv.org/abs/2510.17596) |
| 4 | 16 | 14 | [Izquierdo-Marquez and Torres-Jimenez, cited on p. 6](https://arxiv.org/pdf/2510.17596#page=6) |
| 5 | 15 | 12 | [Published bounds, row for 13 columns](https://github.com/chrispbsmolen/ca-tools/blob/efa8d0aa26462eeb19b9e3c9960a288f158b995b/table/lower_bounds.csv) |
| 6 through 11 | at most 14 | 11 | [Published bounds, row for 12 columns](https://github.com/chrispbsmolen/ca-tools/blob/efa8d0aa26462eeb19b9e3c9960a288f158b995b/table/lower_bounds.csv) and row padding |

The full run rechecks the 18-row bound. Bounds for 14 through 17 rows are external mathematical inputs. Counts indexed by an impossible value of $j$ vanish. All binomial coefficients with infeasible lower indices are zero.

## 3. Counting rows, columns and cells

- P counts pairs classified by their two weights w≤v and intersection a. In order 11, 10, 01, 00 the four cells have sizes $a,w-a,v-a,19-w-v+a$. Pair totals are determined by h. T counts triples by sorted individual weights, their three pair intersections and the triple intersection. Inclusion-exclusion gives their eight positive cell sizes. Reorder equal-weight columns to sort the corresponding two or three intersections. Projecting T onto P counts each pair once per available third column of a specified weight.
- Write R(r,j) for the number of unordered sets of r row indices with j constant columns. Let O(r,j,i) refine that count by the number i of these columns that are all ones.
- The mass is $\binom{19}{r}$. The degree-d moment in j is the sum of $\binom{j}{d}$ over row sets. It equals the sum of $\binom{s}{r}$ over cells of size s in the d-column projections, d from 1 to 3. For O prescribe l ones among those d columns and replace the first binomial by $\binom{i}{l}\binom{j-i}{d-l}$, summing only the cells with l ones. R is recovered by forgetting i. Every pair cell of size r gives an r-set with j exactly two because all other columns must split the cell. No two distinct cells can give the same such row set. This also holds with its number of ones specified. Adding a row cannot increase j, giving the subset incidence upper bounds at each cutoff.
- In a triple of rows the three pair agreement numbers a,b,c have sum $k+2j$, where j is the common agreement count. The variable U(a,b,c) records the sorted three numbers. Marginalizing to R for triples and counting each of the 17 triples on a fixed pair gives two sets of equalities.
- Z(r,s,j) counts a row set of size r with j agreeing columns together with a pair of those columns whose corresponding cell has size s. There are $\binom{j}{2}$ choices. A full cell forces j = 2. The mass with s fixed is counted from P by choosing r rows from the cell. The first moment in j−2 is counted from T by splitting this cell with the third column and counting the r-sets on each half. When dropping a row in the same cell there are s−r+1 possible extensions back. For a fixed pair of rows there are at most 17 containing cells of size three because each has a distinct third row. If h = 0, putting an edge between the two agreeing columns for each such cell gives a triangle-free graph. Three nine-or-larger sides with pair intersections three and two common points would have union of size at least 20.

The subset bound `drop` at a cutoff $c$ is $r\sum_{j\ge c}R(r,j)\le(20-r)\sum_{j\ge c}R(r-1,j)$. The cell-restricted bound `Zdrop` replaces R by Z at a fixed cell size $s$, and $20-r$ by $s-r+1$. Each inequality counts the choices of a deleted row, since every remaining subset still meets the cutoff.

## 4. Extension counts

L(r,j,w) counts, on an r-set with j agreeing columns, a distinguished agreeing side of size w. Forgetting the side gives jR. The number per row set is at most the number of columns of that weight class and at most j. The two possible orientations of a weight class together obey the same cap. The number of sides of size 8 or 9 is the number of constant ones. For degrees 0, 1, 2, choosing that distinguished side and some of the other j−1 columns gives the corresponding moments from the single, pair and triple cell counts.

D(r,j,i) counts a row set with j agreeing columns together with one new row such that i columns remain constant. Every set has 19−r choices. Forgetting the last row gives $ (r+1)R(r+1,i) $ when summed over j. At r = 2 the triple variable U supplies individual coefficients. Counting one and two agreeing columns which survive gives
$$
\sum_i i D(r,j,i)=\sum_w(w-r)L(r,j,w),\qquad
\sum_i\binom i2 D(r,j,i)=\sum_s(s-r)Z(r,s,j).
$$
For each containing cell of size r+1 there is a unique added row giving i = 2. These extensions for the same original set are distinct, so $Z(r,r+1,j)\le D(r,j,2)$.

X(r,j,i,s) counts extensions in D(r,j,i) together with two of the i retained agreeing columns whose common cell has size s. Summing over s gives $\binom{i}{2}D(r,j,i)$. For a fixed r,j,s summing over i gives $(s-r)Z(r,s,j)$. For a fixed r,i,s summing over j gives $(r+1)Z(r+1,s,i)$. If i is larger than two then s is strictly larger than r+1, because a whole cell has exactly its two defining columns constant. For triples of rows lying in a whole 3-cell, keep a subcount of U(a,b,c) called private3. A triple of rows cannot itself be two whole cells. These subcounts are bounded by U with common agreement two. Summing them with multiplicity of each j among a,b,c gives Z(2,3,j). Section 5 gives the H identities.

In the following definitions B(j,s,l) counts a pair of rows with j agreeing columns and two of those columns with cell size s and l common ones in the original orientation. Summing over l gives Z(2,s,j). Summing over s gives $\sum_m\binom m l\binom{j-m}{2-l}O(2,j,m)$. Summing over j counts all choices of two rows from the corresponding cells of P. The first moment in j−2 is the same count after splitting each such cell with a third column, using T.

## 5. Trace and positive semidefinite kernels

For the trace bounds let $x_i$ be an oriented column, $w_i$ its weight, $a_{ij}=x_i\cdot x_j$. The matrix $19a_{ij}-w_iw_j$ is a Gram matrix on the 18-dimensional subspace perpendicular to the all-ones vector. Subtracting a positive semidefinite matrix of rank one and rescaling the vectors does not increase the positive index. Thus for the resulting symmetric matrix M with nonnegative trace, $(\operatorname{tr} M)^2\le18\operatorname{tr}(M^2)$ by Cauchy–Schwarz on the positive eigenvalues. For a single weight w the shift is any scalar scale ≥ w², giving entries $19a_{ij}-\mathrm{scale}$. For the joint versions subtract $s_{w_i}s_{w_j}$ and rescale by $\sqrt{m_{w_i}m_{w_j}}$. The checker requires a nonnegative trace. Diagonal and off-diagonal sums use only weights and P.

Fix a column. Its sides have sizes n and 19−n. On a side of size v, take the vector indexed by ordered lists of e disjoint ordered pairs of row positions. A coordinate of a column indicator is the product of its e differences on the pairs. For columns with x and y ones in the side and z common ones, the dot product divided by $2^e$ is
$$
K(v,e,x,y,z)=\sum_{i=0}^e(-1)^i\binom ei
(z)_{e-i}(v-x-y+z)_{e-i}(x-z)_i(y-z)_i
$$
with falling factorials. A nonzero difference for both columns selects either rows 11 and 00, or 10 and 01. These contribute signs + and −, respectively. Each pair has two orientations. The product of kernels for the two sides is a Gram kernel by taking tensor products. Weight each other column by any integer depending only on its weight and overlap with the anchor. The squared norm of their weighted sum is nonnegative. Sum over anchors of the chosen size. Terms with equal columns use P, the others use T with both orders.

The recurrence `matching` is obtained by conditioning on the first pair. A positive first factor has $z(v-x-y+z)$ choices after dividing by two for orientation. A negative factor has $(x-z)(y-z)$ choices. Remove the two rows and decrease both weights by one. The intersection decreases by one in the positive case only. A factor with too few zeros or ones gives the zero vector. Dividing a coefficient vector by its positive common divisor preserves the inequality.

For any fixed row x represent every other row y by the set of coordinates agreeing with x. Its size is j(x,y). The intersection of two such sets for y and z is the set of coordinates agreeing on all three rows, of size $(j(x,y)+j(x,z)+j(y,z)-k)/2$. Thus the same matching kernels with k positions have diagonal terms given by twice R(2,j) and off-diagonal terms given by U. An unordered row triple contributes all six permutations of its multiset of edges, retaining multiplicity even for equal edge counts. Any integer weight vector indexed by j gives a valid nonnegative sum. The row kernels require no balance hypothesis.

For the auxiliary identity family at h = 0, H(g,j,m) counts ordered distinct row pairs with g ones on the first row, j agreeing columns and m common ones. The second row has $2m+k-j-g$ ones. Each row of weight g has 18 partners, in total $8g$ common ones and $9(k-g)$ common zeros. The reversal equality and sum over first row degrees are immediate. Applying the kernel to the row supports themselves uses O(1,k,g) as the diagonal and H as the ordered off-diagonal counts.

## 6. Incidence profiles for the last three cases

For a fixed pair of rows with j agreeing columns, orient each of those columns to be 11 on the pair. Write m for the number that were constant one before this change, so these m now have weight 8 or 9. The others have weight 10 or 11. Each edge between two columns means that their 11 cell has size three. If j > 2, every 11 cell has at least three points. As before, an edge has a unique third row whose support on these j columns is precisely its two endpoints. Distinct edges give distinct rows. For h = 0 take q = 5, and for h = 1 or 2 take q = 6. If there are at least q edges, select **any** q of them. We do not require the selected edges to comprise all the edges. Only their nonisolated endpoints are initially labelled.

Enumerate all simple graphs of q edges and no isolated vertices. There are 26 for q = 5 and 68 for q = 6. The supplied list is checked independently by componentwise canonicalization. Split each component into degree classes and refine by neighbor counts. Try every order within each final cell, multiplying by the factorial of its size when every pair in it is interchangeable by a transposition. Such a transposition fixes all other vertices, so suppressing these permutations loses only equal strings. The number of occurrences of the least adjacency string is the automorphism group size. Multiply over components and by the factorials for repeated components. Reject any duplicate isomorphism class. A graph with v vertices and automorphism count d represents $\binom{2q}v v!/d$ graphs on 2q labelled vertices after adding isolates. The verified sums are 1,221,759 and 90,858,768, equal to $\binom{\binom{2q}2}q$. This suffices since at most 2q vertices are incident with the selected edges.

For each graph fix two all-one rows, and one incidence row for each edge. There remain 17−q free rows. First place the endpoint columns in graph order, then continue adding further agreeing columns, which are all zeros on the selected incidence rows. Keep every feasible prefix of width at least v. In a true full array all these columns have sizes in 8 through 11, with at most h exceptional sizes 8 or 11. Each must cover every newly formed triple, split the four cells of each preceding column pair, and satisfy the adjacent-cell restriction. An edge cannot have an additional 11 row. All cuts made by the generators follow from these properties.

[check_marks19.py](../experiments/check_marks19.py) verifies the [graph list](marks19.txt). Each line records the number of edges, the number of used vertices, the automorphism group order and one two-bit mask per edge. [flags19.cpp](../src/flags19.cpp) puts the two anchors and the incidence rows in the low bits. For the next column only, recompute the domain of all free assignments. Bit sets of masks disjoint from or containing a prescribed subset remove monochromatic cells unless the fixed bits already give the required literal. For selected edges no free row may be in the intersection. The pair tests first restore the shorter-side orientation from Section 1.

Permuting the free rows and exchanging two interchangeable graph vertices together with their incidence rows preserves every constraint. Maximize the sequence of column keys, each key consisting of total weight followed by the free-bit word read in increasing row order. Two adjacent rows identical on the prefix must have their first differing bits in decreasing order, since a swap would improve the first differing column. In a consecutive pair of interchangeable vertices the later key cannot exceed the earlier one, by the same maximality argument. Both tests therefore preserve a representative. All recorded profile statistics are invariant under these operations.

There is no prefix of width 11 at q = 5 with h = 0. There is no prefix of width 10 at q = 6 with at most two short columns. When v already exceeds a cutoff the program still tries all v endpoints and rejects the computation if a whole set of them can occur. This detail matters for the graph of six disjoint edges. The conclusion extends to all larger widths by taking a subset containing all endpoints. The observed profile counts are 2,729 for q = 5 with no short columns and 13,182 for q = 6 with at most two short columns.

For every row pair with at least q edges, form the following 36 integers.

* The width j, number of short columns in this subarray, m, and number of columns oriented to weight 8.
* The histogram on 0 through 10 of the number of these j columns remaining constant when each of the 17 other rows is adjoined.
* For l = 0, 1, 2 in that order, the seven counts of cells of sizes 3 to 9 as in B. Let e be the sum at size three.

Let F count row pairs by these profiles. Each is at most 171. The sum of their contributions to each D(2,j,i), O(2,j,m), L(2,j,w) and B cannot exceed the respective total because the remaining pairs contribute nonnegatively. Subtract these profile contributions from all counts, leaving row pairs with e ≤ q−1. In particular the residual Z(2,3,j) is at most q−1 times the residual R(2,j) and is at most the residual D(2,j,2) by distinctness of the private rows. For any selected set I of orientation counts l, the number of incident edges using l in I on a remaining pair is at most
$$
\min\left\{q-1, \sum_{l\in I}\binom m l\binom{j-m}{2-l}\right\}.
$$
These are the `profile` inequalities. A row pair with more than the threshold number of edges is counted just once, through its full profile. Choosing another set of marks changes none of the recorded statistics.

## 7. The exact contradiction

Each [JSON certificate](p27) contains a map `proposal`. The keys encode a constraint label and sign. The values are positive integer multipliers. [recount27.py](../experiments/recount27.py) rebuilds each inequality by counting, then forms a signed sum in the convention $a_i x\le b_i$. Equalities may be used in either direction. The upper bounds `short`, `private`, `maxL`, `massL`, `C3`, `drop` and `Zdrop` have sign $+1$. The lower bounds `cell`, `Ocell`, `profile`, `gram`, `rowgram`, `trace` and `joint` have sign $-1$.

Write the sum as $v x\le b$. Each variable $x_j$ is a count between zero and the cap $M_j$ in `max_count`. For example, put $n_r=\binom{19}r$, $p=\binom{27}2$.

| Count | Upper bound |
|---|---|
| P, T | $p,\binom{27}3$, respectively |
| R, O | $n_r$ |
| U, private3 | $n_3$ |
| Z, L | $n_r p,27n_r$, respectively |
| D, X | $n_r(19-r),n_r(19-r)p$, respectively |
| F, B, H | $n_2,n_2p,19\cdot18$, respectively |

Thus $b\ge vx\ge\sum_{v_j<0}v_jM_j$. The last quantity is `floor`. A positive `gap` equal to `floor` minus `rhs` contradicts existence. All arithmetic in this step uses integers of arbitrary precision.

### Worked example with 27 short columns

Write $x_a=P(8,8,a)$ for $a=3,4,5$. In [case 27](p27/k27-h27.json) use these four rows in that order of coefficients.

| Rule | Coefficient of $x_3$ | $x_4$ | $x_5$ | Relation | Right side | Signed multiplier |
|---|---:|---:|---:|:---:|---:|---:|
| Pair count | 1 | 1 | 1 | = | 351 | 34,426 |
| Short sides | 2 | 0 | 2 | ≤ | 162 | 2,071,320 |
| Trace, shift 73 | 9,216 | 324 | 17,424 | ≥ | 1,516,563 | −80 |
| Trace, shift 77 | 14,400 | 36 | 11,664 | ≥ | 1,366,875 | −239 |

The sum gives $-1814x_3-98x_4-4550x_5\le-100370799$. Yet $x_a\le351$, so the left side is at least $-2268162$. This gives a contradiction of $98102637$.

### Result over all cases

The [per-case table](CASES.md) lists all 28 checks. The 8,702 selected terms give a positive gap in every case, the smallest being 31,758,742 at $h=17$. The integer combinations exclude every possible number of short columns. Consequently no 19-row array exists. Together with the 20-row witness this proves the claim, subject to the stated smaller bounds and verification of the finite computations.

Run `python3 verify.py` from the repository root. The shorter command `python3 verify.py --quick` assumes the 18-row exclusion.
