# Mixed covering arrays with four ternary factors

[The proof and parameter table](certificates/FAMILY.md) give exact test counts at strength $r+2$ for $r$ large factors, four ternary factors and a specified number of binary factors. For example, if every large alphabet has at least seven symbols and there are one to six binary factors, the minimum is $10\prod_i a_i$, where the $a_i$ are the large alphabet sizes. This holds for arbitrary r. With seven or more binary factors, the lower bound is $11\prod_i a_i$.

The results concern complete interaction coverage with unconstrained factors. A forbidden combination could change both the lower bound and the validity of a witness.

## Reproduce the finite checks

From the repository root with Python 3.10 or newer on Linux, run

~~~sh
python3 -B proofs/mixed/ternary-binary/verify.py
~~~

No package installation or solver is needed. The checker enumerates 136 normalized ten-row tables and all 512 binary cuts up to complementation for each table. The largest compatible set has size six in every table. It verifies two explicit arrays both by intersecting row masks for every pattern and by projecting actual rows.

| Factor levels | Strength | Tests | Factor sets | Interactions | Witness |
|---|---:|---:|---:|---:|---|
| $5^2 3^4 2^6$ | 4 | 250 | 495 | 29,587 | [Text](data/mixed/base55.txt) |
| $5^3 3^4 2^3$ | 5 | 1,250 | 252 | 85,359 | [Text](data/mixed/base555.txt) |

The exponents count factors. Each witness has one test per line and one zero-based digit per factor. The [ten-row base arrays and shifts](certificates) are literal JSON. The program tests every required projection of the successive translated sets in the proof. It also generates and checks examples with 420, 225 and 80 tests.

## Generate an example

This produces a 420-row suite for two factors with 6 and 7 choices, four ternary factors and four binary factors. Its strength is four, with 21,129 required interactions. Use a fresh output path.

~~~sh
p=proofs/mixed/ternary-binary
python3 -B "$p/experiments/shift_verify.py" "$p/certificates/shift-6-4.json" --sizes 6 7 --binary 4 --output example-67.txt
~~~

In a file named `shift-a-b.json` the list contains `a` translations and supports up to `b` binary factors. Every number in `--sizes` must be at least `a`. Choose `--binary 0` for the all-ternary suffix. Output columns are the requested large factors, four ternary factors, then the selected binary factors. Symbols are zero-based integers separated by spaces. Each additional large factor multiplies the row count by its alphabet size, so check the expected file size before generating a large array.

The small literal examples and the translation constructions use different hypotheses. Some parameter ranges are covered only by the literal examples and their enlargements, as explained in the [proof](certificates/FAMILY.md).
