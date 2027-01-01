# Every optimal 18 × 20 array has a three-point cell

**Claim.** In any 18-row binary strength-three covering array on 20 columns, there are two columns and a setting of their two bits that occur together in exactly three rows. This gives a way to choose a starting subarray for an exhaustive search. It leaves the classification of optimal arrays open.

The optimal number of rows for 20 columns was already known. See the [source for the 17-row bound](../../../../../../SOURCES.md) and the [18-row witness](../data/upper20.txt). The structural argument below is independent of that bound.

## Notation

A cell is the set of rows with a specified word in two specified columns. A level is the set of rows with a specified symbol in one column. Refer to the [21-column argument](../../../21-columns/marked-extension/certificates/ROBUST.md) for the chain bound and the local table inequality. Here the array has 20 columns. The distance d of two rows is their Hamming distance.

Each level has size 8, 9 or 10, by the chain bound for the other 19 columns. Pair cells have size at least two. Let u count columns with a smaller level of size eight. Here z counts size-two cells and T counts size-three cells whose containing levels sum to 17 or 18. For a fixed row pair, take its j agreeing columns as vertices. Join two for every cell counted by T that contains this row pair. This graph is triangle-free. Call its edge count h. Every three-point cell is split by all 18 other columns, so the three distances on its rows sum to 36. The number of agreements is $j=20-d$. A two-row cell gives a distinct row pair with d=18, j=2, h=0.

For the triangle claim, if three vertices were pairwise adjacent, the three containing level sizes would have sum at least 26. Each pair intersection has size three, and the triple intersection contains the distinguished pair. Their union would have size at least $26-9+2=19$.

## Mixed weights

Use $e=d-11$, $E=\lfloor e^2/4\rfloor$, $r=\lceil e/2\rceil$ for each unordered pair of rows. Write $9\pm p$ for the numbers of rows in each parity class. The count of even j is $72+p^2$. We have
$$
\begin{split}
4E&=2\binom j2-17j+81-[j\text{ even}],\quad 2r=d-11+[d\text{ even}],\\
\sum j&=1440+u,\qquad
\sum \binom j2=6080+\sum D,\\
4\sum E&\le 4T+16z+1-u(18-u)-p^2,\quad
2\sum r=9-u+p^2 .
\end{split}
$$

For a column pair with cell sizes $n_i$, put $D=\sum_i\binom{n_i}{2}-32$. The table inequality checked on all 46 ordered tables is $2D\le 2c+4T_{\rm pair}+16z_{\rm pair}$, where c indicates that both columns have a smaller level of size eight. Sum c over column pairs to get $\binom{u}{2}$. A column contributes either 72 or 73 agreeing row pairs. Counting two agreements in a pair of rows gives the sum of the cell binomials. Combining these counts yields the displayed bound on $\sum E$. The parity identity for r uses $j=20-d$, so j and d have the same parity.

Let $B=6E+3r$, $W=\min(3,\max(e,0))$. Every distance triple of total 36 has total W at least 3. Each of the T cells contributes that much to the sum of hW over row pairs. Suppose $2hW\le B$ everywhere. Since B is nonnegative and B at d=18 is 84, each size-two cell allows a discount of at least 24. Thus
$$
 24T\le 4\sum 2hW \le 4\sum B-96z \le 24T+60-6u(19-u).
$$
This is impossible for $1\le u\le18$. Using Mantel's theorem and checking $h\le\lfloor j^2/4\rfloor$ gives these possibilities for a strict overload. In particular a pair with a positive number of incident three-point cells exists. If all j agreeing columns are taken, every other column must disagree on the pair.

| d | j | minimum h |
|---:|---:|---:|
|12|8|2|
|13|7|3|
|14|6|4|
|15|5|6|

## All columns balanced

Suppose u=0 and T=0. Each column has nine ones, so the total number of ones is even. There are an even number of odd rows, hence p is odd. Since E=12 on each of the z distinct row pairs of two-point cells,
$48z\le16z+1-p^2$.
Consequently z=0, $|p|=1$, and every E is zero. All column intersections have size 4 or 5 (the opposite intersections are equal and the other two have complementary sizes summing with them to 9). Every row distance lies in $\{10,11,12\}$. There are eight rows of one parity (set A) and ten of the other (set B). Every cross distance is 11. The sum of distances from each row is $20\cdot9=180$. Within A all distances are 10. Within B each row has one partner at distance 12 and all other distances 10. Thus there are five disjoint partner pairs.

Replace bits by signs and let X be the resulting 18 by 20 matrix. Let w be any column of X, let s be the absolute sum of w on A, and let a count the partner pairs with equal signs in w. The Gram matrix $XX^\top$ has diagonal 20, cross entries −2, partner entries −4 and all other off-diagonal entries zero. The Gram matrix $X^\top X$ has diagonal 18 and off-diagonal entries ±2. Since w sums to zero,
$$
 360+4s^2-8(2a-5)=w^\top XX^\top w=18^2+19\cdot 4=400.
$$
It follows that $(s,a)$ is (0,0), (2,1) or (4,4). The five partner pairs have eight agreements apiece, so the sum of a over the twenty columns is 40. Even if every column with $s\ne4$ contributed one, there must be at least seven columns with $s=4$.

Orient each of these columns to have six plus signs on A. It has three plus signs on B, with four partner pairs equal and one mixed. Therefore precisely one partner pair carries two plus signs. If two such columns shared that pair, their plus sets would intersect in at least $6+6-8+2=6$ rows. This contradicts the upper bound five, valid under independent sign changes. The required seven columns cannot use just five different pairs. This proves T>0.

## At most one balanced column

Finally let u=19 or 20. Suppose there is no size-three cell at all. The E inequality shows $32z\le 1+u(u-18)\le41$, so at most one two-point cell occurs. Orient the short columns to weight eight. Discard one of the short columns of an exceptional short-short pair if necessary. At least 18 short columns remain, each pair having all cell sizes at least four. Thus the intersection of any two of their one-sets is exactly four. Center each column vector by subtracting $8/18$ times the all-ones vector. Their Gram matrix is $4I+(4/9)J$, positive definite. All vectors lie in a 17-dimensional subspace, a contradiction.

## Application and checks

Any size-three cell has three agreement counts summing to $60-36=24$. It therefore has a row pair agreeing in at least eight columns. Select eight agreeing columns containing the two endpoints. The anchor pair is oriented to 11 throughout these eight. The private third row has ones exactly at the endpoints among the eight. Other columns can agree as well. When $u\ge19$, allow endpoint level sums outside 17 and 18 in this last argument. For a general anchor selected by the mixed-weight table the sum restriction and lower bounds on h still apply.

From the repository root run

~~~sh
python3 -B proofs/strength-3/binary/20-columns/three-point-cell/experiments/twenty_bound.py
~~~

The [checker](../experiments/twenty_bound.py) enumerates the distance triples, the overload thresholds and the possible sign profiles. It also verifies every projection of the witness. To regenerate the witness, use `python3 verify.py --only-21 --output run20`, then compare `run20/extension/positive.txt` with [upper20.txt](../data/upper20.txt). It comes from the positive test at frame 977 (zero-based, width eight, type 1). The 20-column argument needs no negative extension search.
