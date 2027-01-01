# Evidence and attribution

## The 26-column result and the partial 25-column result

The [proof for 26 columns](proofs/strength-3/binary/26-columns/projection/certificates/PROOF.md) builds on the [earlier 27-column calculation](https://github.com/KoukiHama/covering-array-proofs/tree/d054264afaf846275a6a254dba765c0536a5ab7c) and the work of Yiming Tao cited below. Its extra ingredients include an eight-point cut classification, oriented incidence counts and two local extension exclusions. A second implementation of extension shares the generation of the input prefixes. The 20-row construction is due to Christopher Smolen. The [projection, original data and CC BY 4.0 attribution](proofs/strength-3/binary/26-columns/projection/data/README.md) specify the two deleted columns.

The [25-column certificates](proofs/strength-3/binary/25-columns/partial-projection/certificates/PARTIAL.md) adapt the incidence counts to 24 cuts per short side. They exclude seven or more short columns only. They do not use the local extension conclusions at 26. The short-column multiplicity bound is stated in full to avoid applying the special two-short bound outside its range.

## Reproduction of the 21- and 22-column results

The [included 19-row array](proofs/strength-3/binary/22-columns/extension/README.md) was obtained by completing the 27th sorted record of the five-edge enumeration. A separate positive test uses the equivalent prefix identified from an extension of the [BeatArXiv 19-row example](https://beatarxiv.org/problems/covering-array-t3-k21-v2/). The marked-pair lower bound and earlier reports are credited below. No novelty is claimed for these exact values.

## The 27-column result

The claim concerns the **lower bound for 27 binary columns at strength three**. The 20-row upper bound is known. Its source, CC BY 4.0 attribution and the exact projection are recorded in the [witness notes](proofs/strength-3/binary/27-columns/projection/data/README.md).

The projection inequalities, trace bounds and matching kernels build on Yiming Tao, [*The exact value of CAN(3,28,2) and a lower bound for CAN(7,32,2)*](https://doi.org/10.5281/zenodo.25047109), 2026, and the associated [verification code](https://github.com/yimingtao1yi/binary-covering-array-bounds/tree/main/strength3). A lower bound on 28 columns alone does not imply the same lower bound on 27. In the 27-column argument a short side can have up to six exceptional cuts. We use additional counts of how many columns are constant when a row is adjoined and a finite classification of agreement profiles for the last three cases.

Numerical optimization proposed multipliers during discovery. The verifier only uses the saved integer proposals. It derives the coefficients, checks signs and bounds the resulting sum. Replaying the discovery process is outside this package.

## Smaller bounds used in the proof

- **18 rows.** [The included 21-column exclusion](proofs/strength-3/binary/21-columns/marked-extension/certificates/ROBUST.md) uses the marked-pair arguments discussed in the [Left to Solve problem](https://lefttosolve.com/cs/p/covering-array-binary-strength3) and weights from [CommanderCRM's PR 423109](https://github.com/lefttosolve2/open-math-agents/pull/423109). [Siddharth Ravi's issue 422331](https://github.com/lefttosolve2/open-math-agents/issues/422331) also reports the 21- and 22-column results. The full verifier regenerates the frames and excludes their extensions without fetching these sources.
- **17 rows.** Irene Hiess and Ludwig Kampel, [*Determining Covering Array Numbers via Balanced Covering Arrays*](https://doi.org/10.1016/j.disc.2026.115553), [preprint, Theorem 1](https://arxiv.org/abs/2510.17596v1). The maximum is 16 columns.
- **16 rows.** I. Izquierdo-Marquez and J. Torres-Jimenez, *New optimal covering arrays using an orderly algorithm*, Discrete Mathematics, Algorithms and Applications 10 (2018), 1850011. The exclusion of 15 columns is stated on [page 6 of the Hiess and Kampel preprint](https://arxiv.org/pdf/2510.17596v1#page=6).
- **14 and 15 rows.** We use the bounds of 11 and 12 columns respectively, as recorded in the [lower-bound table](https://github.com/chrispbsmolen/ca-tools/blob/efa8d0aa26462eeb19b9e3c9960a288f158b995b/table/lower_bounds.csv) for $t=3,v=2,k=12,13$. It cites the [SBA Research classification data](https://srd.sba-research.org/data/balca) associated with L. Kampel, I. Hiess, I. S. Kotsireas and D. E. Simos, [*Balanced covering arrays: a classification of covering arrays and packing arrays via exact methods*](https://doi.org/10.1002/jcd.21876), Journal of Combinatorial Designs 31 (2023), 205–261. We use the covering-array bounds. We impose no balance hypothesis on a hypothetical array.

The 14–17 row bounds are cited inputs. The repository does not repeat their classifications. The combinatorial arguments also invoke Sperner's theorem, the Kruskal–Katona shadow theorem, Mantel's theorem and elementary linear algebra.

## The 20-column structural result

The [three-point-cell argument](proofs/strength-3/binary/20-columns/three-point-cell/certificates/STRUCTURE.md) adapts the marked-pair counts to 20 columns and adds the parity and Gram arguments for the extreme cases. The 18-row example comes from the included positive control. Its optimal row count uses the published result on 17 rows cited above. No priority is claimed for the number of rows or for a classification of arrays.

## Mixed-level results

The [literal witnesses and translations](proofs/mixed/ternary-binary/README.md) are computational constructions from this project. The finite checks use their entries directly. They are separate from the cited binary array data and results. The lower bound uses elementary counting and an included ten-row classification. The constructions use standard operations on covering arrays, including fixing levels, replacing symbols by their preimages and translating in finite groups. No novelty is asserted for these techniques or for the individual parameter values.

## Scope of the claim

At [Covering Array Tools commit efa8d0aa2](https://github.com/chrispbsmolen/ca-tools/tree/efa8d0aa26462eeb19b9e3c9960a288f158b995b), the lower-bound table assigns 18 to $k=17,\ldots,27$ and 20 starting at $k=28$ for binary strength three. The table is a dated comparison point. Earlier results can exist outside any one table. No priority, external acceptance, peer review or proof-assistant verification is claimed.

OpenAI Codex assisted with the computational research, programming, validation and exposition. The mathematical reductions, source code, integer certificates and disclosed inputs are provided for independent scrutiny.
