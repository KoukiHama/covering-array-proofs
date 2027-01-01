# Optimal mixed covering arrays with four ternary factors

These results concern **unconstrained** test generation. A mixed covering array of strength t contains all settings on every set of t distinct factors, whose alphabet sizes may differ. The proof combines small explicit arrays, finite counting and a construction valid for arbitrary strength. We make no claim of priority.

Let $r\ge0$. Take $r$ large factors with alphabet sizes $a_i$, four ternary factors, and $m$ binary factors. Write $A=\prod_i a_i$ with the empty product 1. Require strength $r+2$.

| Number of large factors | Minimum size of each large alphabet | Range for m | Minimum number of runs |
|---|---:|---:|---:|
| 0, 1 or 2 | 5 | 1–6 | 10A |
| 3 | 5 | 1–3 | 10A |
| arbitrary | 5 | 1 | 10A |
| arbitrary | 6 | 1–4 | 10A |
| arbitrary | 7 | 1–6 | 10A |
| arbitrary | 5 | 0 | 9A |

For $m\ge7$, at least $11A$ tests are needed. The lower bounds require no size condition on the large alphabets. No optimality claim is made here for other combinations of parameters.

## Lower bounds

For each assignment to the large factors, the small factors must form a strength-two array. Two ternary columns need nine rows. At nine rows every pair of ternary columns is orthogonal. There are twelve three-point level sets in the four columns. Any pair of rows belongs to at most one of them, since agreeing on two columns is impossible. A binary column splitting each such triple would cut two pairs per triple. That would need 24 distinct pairs across the two classes. Their product is at most 20.

For ten rows, fix the first two ternary coordinates to the nine grid points in lexicographic order followed by a second occurrence of (0,0). This is always possible by relabelling the repeated pair and ordering the rows. The third coordinate on each grid row with first symbol 1 or 2 must be a permutation of the ternary alphabet. On the four positions with first symbol 0 there is one repeated value, which we name 0 independently in each remaining ternary column. Enumerating the twelve possible orders there and the six orders in each of the other two rows, retaining coverage with the second coordinate, gives 24 choices. Among ordered pairs of them 136 cover one another.

For each of these 136 tables, enumerate all 512 binary cuts having first bit 0, retaining both values in each ternary level. Complementation preserves all conditions. Two cuts must realize all four words. Enumerate all subsets of a fixed cardinality, stopping once none is mutually compatible, since every larger clique contains a smaller one. Eight tables allow six individual cuts and 128 allow nine. In both groups the largest mutually compatible collection has size six in every table. The enumeration is `cell_capacity` in [family_verify.py](../experiments/family_verify.py). This accounts for equivalence under orientation and the initial row permutation. Sum the resulting slice bounds over the $A$ disjoint assignments.

## Explicit arrays at small strength


[The 250-row array](../data/mixed/base55.txt) at strength four has alphabets $5^2 3^4 2^6$, with 29,587 obligations in 495 projections. [The 1,250-row array](../data/mixed/base555.txt) at strength five has alphabets $5^3 3^4 2^3$, with 85,359 obligations in 252 projections. Each large-factor assignment appears in exactly ten rows. Both witnesses are checked by intersecting the row sets of every required pattern. The witness search used an affine plane over the field with three elements plus a repeated point in each slice. A second SAT stage assigned binary labels. For three large factors we found the first stage by assigning shifts on a 5-by-5 plane to the quotient $(i+k,j+k)\bmod 5$. The coordinate lines map to rows, columns and diagonals of this plane. These discovery choices play no role in the lower bound.

Two operations extend the examples. Fix some large coordinates to 0 and delete the corresponding columns. Each removed factor reduces the required strength by one. To enlarge alphabets use any surjections to five symbols. For each large tuple take the ten rows for its image, replacing the large labels by the actual tuple. For any requested interaction first solve its image, then select preimages compatible with the prescribed labels and arbitrary preimages on the remaining large coordinates. This preserves coverage. Dropping binary factors preserves the required strength here.

## Arbitrary strength by sums of translations

Let $G=(\mathbb Z/3)^4\times(\mathbb Z/2)^m$. Each certificate contains ten base points $B$ and a list of shifts $S$ of length 5, 6, 7 or 8. For every large factor choose a surjection $f_i$ from its alphabet to the positions in S. For each assignment $x$ append to it all ten suffixes
$$
 b+\sum_i S_{f_i(x_i)},\qquad b\in B.
$$
All additions are in G. In an interaction of size $r+2$, let d be the number of large factors not specified. Exactly $d+2$ small factors are specified. The suffixes range over a common translate of
$$
 V_0=B,\qquad V_{d+1}=\{v+s:v\in V_d,\ s\in S\}.
$$
Surjectivity and independent choices of the free factor values give equality here. Translation permutes symbols in each coordinate, so it suffices to check strength $d+2$ on $V_d$. Only $0\le d\le m+2$ can occur. The number of large factors no longer occurs in the check.

- [Five shifts for one binary](shift-5-1.json) give 10, 50, 122 and 162 distinct suffixes.
- [Six shifts for four binaries](shift-6-4.json) give 10, 60, 210, 536, 976, 1,224 and 1,296 distinct suffixes.
- [Seven shifts for six binaries](shift-7-6.json) give 10, 70, 280, 830, 1,916, 3,442, 4,682, 5,120 and 5,184 distinct suffixes. The earlier [eight-shift witness](shift-8-6.json) is also verified. Six is the maximum possible number of binary factors at this test count, by the ten-row check above.
- For zero binary factors project the first template to four ternary coordinates and delete one copy of the sole repeated base point. This removes only a duplicate in each slice. The same finite check is included.


The finite check of the ternary-only construction projects both the base and shifts to their four ternary components. Projection commutes with the group sum. At most two large factors can be free in this case, so the levels d = 0, 1, 2 suffice. Deleting binary columns from the other constructions gives every smaller positive number of binary factors in the table.

## Checking the claims

From the repository root run `python3 -B proofs/mixed/ternary-binary/verify.py`. See the [reproduction and generation notes](../README.md) for the expected counts. The two literal arrays, the ten-row classification and the four translation certificates are all checked with standard Python. Numerical optimization and the choice of discovery method are outside the proof.
