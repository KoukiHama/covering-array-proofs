# A necessary condition for 19 tests on 25 binary factors

**Partial result.** Under the same small-array bounds as the [shared projection proof](../../../27-columns/projection/certificates/PROJECTION.md), any 19-row binary array of strength three on 25 factors has **at most six columns with a side of size eight**. This is a partial exclusion. It neither supplies a 19-row array nor proves that the 20-row array is optimal.

From the repository root run `python3 verify.py --columns 25`. The [19 certificates](CASES.md) cover $7\le h\le25$. This computation makes **no decision for $0\le h\le6$**. Any smaller array could be padded to 19 rows, but the existence of 19 rows remains undecided by this result. Removing the last column of the [26-column witness](../../../26-columns/projection/data/upper26.txt) gives the upper bound 20.

## Counts for 25 factors

Orient each column with fewer ones than zeros. The slice on either value is a strength-two array with 24 columns, requiring at least eight rows. The only possible weights are eight (short) and nine. Let h count the short columns. The parameter-dependent right-hand sides for 25, including all moment counts, use 25 throughout. The same agreement caps remain valid because the bound on j constant columns on r rows depends only on 19 and r. No local extension result for 26 factors is imported. No high-incidence profiles or conditional hypotheses about such extensions are used.

Use Sections 1–4 and 7 of the [26-column argument](../../../26-columns/projection/certificates/PROOF.md), substituting $k=25$ in the counted choices and replacing 25 other columns by 24 on each short side. In the two-point adjacency argument the 23 remaining columns still exceed the antichain bound of 20. The constraints `limit_m` and `FSforced` are never used here. The [arithmetic checker](../experiments/recount25.py) loads its own isolated copy of the coefficient code.

The first 15 certificates, for h from 25 through 11, use the base incidence and squared norm estimates. The remaining four add the row and orientation equations of the linked 26-column proof, together with the [cut catalogue](cuts24.txt) adapted to 24 other columns. The exact number of eight-point catalog orbits, in order of 0 through 6 unbalanced cuts, is 11,952, 3,267, 347, 23, 3, 1 and 3. Their orbit sizes sum to 539,687,680. The audit checks 15,596 representatives against all 628,830,720 permutation images including stabilizer repetitions. To bound the number q of unbalanced cuts use the shadow bound q + 35 − KK(q) ≥ 24 from the 26-factor proof with the new threshold. All q through 24 are tested.

## Short-column duplicates

For the direction counts, an unordered pair of columns at which both entries are short ones can produce at most two ordered anchors. In Y, every extra occurrence belongs to just such a pair. A row pair with u short 1-agreements contributes $\binom{u}{2}$ to the sum of J2 over cell sizes, and u to SE at bit one. Consequently the corrected inequality in the group (j,m) is
$$
 2\sum_s J2(j,m,s)\ \le\ (\min(h,m)-1)\,SE(j,m,1)
$$
for $h,m\ge2$. This follows from $0\le u\le\min(h,m)$, before any aggregation. The 11 duplicate count is by unordered pair of short columns, for each specific row subset. Even when more than two columns are short, the multiplicity for a fixed *pair of columns* remains at most two. Summing by m gives S8dbl. If there are no Y incidences at j and size s, no such duplicate can be present. Summing S8dbl for fixed r,s over j gives $\binom{s}{r} P(8,8,s)$ by choosing the row subset inside each short-short cell. The total count and first moment J20 and J21 likewise choose an unordered pair of short columns, rows inside their 11 cell, and, for the first moment, an additional column that is one on the chosen row pair. There is no restriction to two short columns in these counts.

This factor is important. For example, three short 1-agreements contribute three unordered pairs and six ordered anchors. Imposing the bound for two short columns here would exclude valid local counts. No certificate relying on that restriction is used.

## A further inequality for seven short columns

For a single row pair with u short 1-agreements and any integer z, $(u-z)(u-z-1)\ge0$. Sum over row pairs in group (j,m) and use the identity for J2. The resulting valid lower inequalities are
$$
2\sum_s J2(j,m,s)-2z\,SE(j,m,1)+z(z+1)O(2,j,m)\ \ge\ 0.
$$
The program uses $1\le z<\min(h,m)$. These are valid over the convex hull of realizable incidence vectors, without requiring a mixed integer solver. The previous corrected upper inequality remains in force. The vector of 16,289 multipliers gives nonnegative coefficients and right side −1,000,003,320,850. This excludes h=7. Nothing is assumed about widths, about high-incidence profiles or about the existence of a real-valued optimizer.

## Arithmetic

At $h=10$ two negative final coefficients remain. The count bounds give a lower bound of −903,836,706,183 for the weighted sum. This exceeds its upper bound of −1,000,001,526,303 by 96,164,820,120. The [case table](CASES.md) records the corresponding arithmetic for every certificate. There are 84,933 nonzero integer multipliers across the 19 cases. The lower bound for each sum exceeds the upper bound. Thus $h\le6$ is necessary.
