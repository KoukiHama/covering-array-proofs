# Why 18 rows cannot cover 21 binary factors

**Lemma.** A binary strength-three covering array with 18 rows has at most 20 columns. This supplies the two-row agreement bound in the [27-column proof](../../../27-columns/projection/certificates/PROJECTION.md). No other covering-array lower bound is needed for this lemma.

The argument below specializes the marked-pair method to complete coverage. Its sources include Left to Solve research notes 3388988, 3401345 and 3402452 and the distance weights in [CommanderCRM, PR 423109](https://github.com/lefttosolve2/open-math-agents/pull/423109), revision [47575a6](https://github.com/lefttosolve2/open-math-agents/commit/47575a669d902319f41a4594aeb8712a21ed5166). See also the [independent work reported by Siddharth Ravi](https://github.com/lefttosolve2/open-math-agents/issues/422331). We claim no priority for the 21-column lower bound.

## 1. Find a pair of rows with many small cells

Assume an 18 by 21 array exists. The four cells of any two columns each have size at least two, since every further column must split each cell. Every side of every column has size at least eight. To see this, on a side of size at most seven the other 20 columns give a strength-two array. Pad it to seven rows by repetition and complement columns to make the first row zero. The one-sets on the remaining six positions form an intersecting antichain. At most ten are triples, by pairing complementary triples. A uniformly random maximal chain meets this antichain at most once, yet its expected number of hits is at least $10/20+10/15>1$. This argument also works if there are only 19 other columns. Thus each side has size 8, 9 or 10.

Write $u$ for the number of columns with an eight-point side, $z$ for the number of two-point cells in all column pairs and $9\pm p$ for the numbers of rows of each parity. Repeated row words still have distinct indices. Two rows in a two-point cell agree on precisely its defining columns. Thus the $z$ cells give distinct row pairs at distance 19.

Count in $T$ each three-point cell whose two defining sides have sizes summing to 17 or 18. On these three rows all 19 other columns split 2 to 1. The three pairwise distances sum to 38.

For a row pair at distance $d$ put $j=21-d$. Orient all $j$ agreeing columns to be one there. Let $h$ count cells in $T$ containing that pair. Each gives an edge on the agreeing columns. Its third row has ones on exactly those two endpoints among the $j$ columns, because each other agreeing column splits the cell. Different edges therefore have different third rows. A triangle would give three sides of total size at least 26, pairwise intersections of size three and a triple intersection of size at least two. Their union would have size at least $26-9+2=19$. Hence $h\le\lfloor j^2/4\rfloor$ by Mantel's theorem.

## 2. Distance inequalities

For each of the 153 unordered row pairs put
$$
e=d-11,\qquad E=\lfloor e^2/4\rfloor,\qquad r=\lceil e/2\rceil.
$$
Over all pairs,
$$
4\sum E\le 4T+16z-60-u(20-u)-p^2,\qquad
2\sum r=90-u+p^2.
$$

Indeed $4E=2\binom j2-19j+99+[j\text{ even}]$. The number of even $j$'s is $81-p^2$, since then $d$ is odd. The sums of $j$ and $\binom j2$ are $1512+u$ and $6720+\sum D$, respectively. For each column pair with cell sizes $a,b,c,d'$, write $D=\sum_x\binom{x}{2}-32$, counting the four sizes with multiplicity. Let $I$ indicate that both columns have eight-point sides. Enumerate all 46 ordered tables with each cell at least two, total 18 and all four margins in 8 through 10. With local counts $T_0,z_0$, the pairs
$(2D-2I-4T_0,z_0)$ are $(0,0),(8,1),(16,1),(24,2)$. In particular the first entry is at most $16z_0$. Summing uses $\sum I=\binom u2$. The second identity follows from $\sum e=18-u$ and the $72+p^2$ odd values of $e$.

Define
$$
B=9E+3r,\qquad W=\max(r,0)+3\min(2,\max(e-1,0))-[d=14].
$$
Both are nonnegative. For all 59 sorted triples of distances in 0 through 21 with sum 38, the sum of the three $W$'s is at least 9. Counting incidences of cells in $T$ gives $9T\le\sum hW$. The two identities above give
$$
\sum B\le 9T+36z-\tfrac34\big(u(62-3u)+p^2\big).
$$
If every pair satisfied $hW\le B$, each of the $z$ pairs at distance 19 would leave at least 100 units unused, by the bound on $h$. Thus
$$
\tfrac34\big(u(62-3u)+p^2\big)+64z\le0.
$$
This is impossible for $1\le u\le20$ or $z>0$. In either case some row pair has $hW>B$. Direct substitution leaves the four possibilities below.

| Distance | Agreeing columns | Minimum edges |
|---:|---:|---:|
| 12 | 9 | 4 |
| 13 | 8 | 4 |
| 14 | 7 | 4 |
| 15 | 6 | 6 |

For the remaining cases $u\in\{0,21\}$ and $z=0$, the first distance inequality gives $\sum E<T$. Define $\alpha=\min(2,\max(0,d-12))$. Every distance triple with sum 38 has total $\alpha$ at least two. Thus some pair has $h\alpha>2E$. The possibilities are $j=8,7,6$ with $h$ at least $3,3,5$, respectively. [robust_bound.py](../experiments/robust_bound.py) checks all finite scalar claims, including conservative slack sufficient for these inequalities.

## 3. Enumerate the marked subarrays

Choose exactly the stated minimum number of edges. If $j=9$, four edges have at most eight endpoints, so choose eight agreeing columns containing them. Otherwise use all $j$ agreeing columns. These columns form a frame of width $k=6,7,8$. Type 0 allows weights 8 through 10. Type 1 has all weights 9 and type 2 has all weights 8 or 10. Only width 8 of type 0 can have a further agreeing column, and then at most one.

[deck.cpp](../src/deck.cpp) enumerates all permutations of the vertices of each [representative graph](robust-graphs.txt). It checks the orbit sizes, disjointness and total $\binom{\binom{k}{2}}{M}$ for $M$ selected edges. Each edge is encoded by the mask of its two endpoints. The two distinguished rows are all ones, followed by one specified incidence row per selected edge and $16-M$ free rows. Extra edges are allowed.

Each prospective column is a bit vector on the free rows. Require the weight for its type, the prescribed edge sums and no further common one for the endpoints of any selected edge. Every earlier pair cell has to split. If a literal is absent on its fixed positions, remove every vector omitting that literal on its free positions. The generator also tracks vectors with one omission in a separate domain. Only frames of cost zero enter this proof. Tracking extra vectors cannot remove a zero-cost solution. Partial frames must have each pair cell of size at least two and each shared 11 cell of size at least three, as another agreeing column must split it.

Maximize the ordered list of free-bit masks lexicographically over free-row permutations and automorphisms of the selected graph, permuting its incidence rows accordingly. In adjacent free rows tied on the prefix, a one cannot appear at the lower bit and a zero at the higher bit of the next mask. A swap would increase the list. If the first moved column of an automorphism is $i$ and its image is $j$, mask $i$ must be at least mask $j$, by the same maximality argument. These restrictions hold simultaneously for a maximum. After a literal coverage check, group columns by invariant profiles and permute within ties. Merge only identical sorted lists of the 16 row words after this reordering, preserving the distinguished rows. Such a permutation transports any extension.

## 4. Exclude every extension

[robust_extend.cpp](../src/robust_extend.cpp) runs with omission budget zero and its optional root symmetry filter disabled. Enumerate all $2^{16}$ assignments for each permitted pair of anchor bits. Complement a disagreeing column to read 01 and an agreeing one to read 11. Require the weight for its type. Keep a candidate exactly when it splits every pair cell in the frame.

Join two candidates when the agreement rule holds and all their triples with a frame column are covered. For each cell of the candidate pair, a missed word is equivalent to containment of that cell in one side of a frame column. The table `mono` counts these containments, with both sides counted for the empty set. Thus a completion must be a clique of size $21-k$ satisfying all remaining triples.

Discard vertices of degree below the required clique size minus one. At a node needing $l$ further vertices, greedily remove at most $l-1$ independent sets from a temporary copy. Every completion has a pivot left over, since it can use at most one vertex per removed set. Try the remaining pivots in decreasing order, dropping a pivot from later siblings. A completion is considered at its first such pivot. Intersect with that pivot's neighbors, then test each surviving candidate with this pivot and each previously chosen vertex. All completed triples are thereby enforced. Reject a node when the size bound precludes a clique. No time cutoff enters the decision.

| Width | Type 0 frames | Type 1 frames | Type 2 frames |
|---:|---:|---:|---:|
| 6 | 10 | 9 | 17 |
| 7 | 8,255 | 970 | 1,424 |
| 8 | 3,364 | 1,626 | 1,137 |

The [driver](../experiments/prove21.py) verifies consecutive, disjoint intervals over all nine lists, **16,812 frames** in 2,136 blocks. It also finds and checks an 18 by 20 positive control using width 8 and type 1. No frame extends to 21 columns. Every hypothetical array would supply one, which proves the lemma.

From the repository root, run `python3 verify.py --only-21`.
