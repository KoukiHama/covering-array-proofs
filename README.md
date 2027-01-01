# Covering Array Proofs

Computer-assisted proofs of how many tests are needed for complete interaction coverage. Each result includes a mathematical argument and code to replay the finite checks offline.

## Binary factors with three-way interactions

A binary covering array of strength three is a table of zeros and ones. Each row is a test. Choose any three columns and all eight possible settings must occur among the rows. CAN(t, k, v) is the fewest rows for strength t, k columns and v values per column.

| Result | What is checked | Evidence |
|---|---|---|
| **CAN(3, 26, 2) = 20** | A 20-row witness and an exclusion of 19 rows using local extension searches and integer inequalities | [Proof](proofs/strength-3/binary/26-columns/projection/certificates/PROOF.md) · [27 cases](proofs/strength-3/binary/26-columns/projection/certificates/CASES.md) · [20 tests](proofs/strength-3/binary/26-columns/projection/data/upper26.txt) |
| **CAN(3, 27, 2) = 20** | A separate, shorter exclusion using projection and agreement profiles | [Proof](proofs/strength-3/binary/27-columns/projection/certificates/PROJECTION.md) · [28 cases](proofs/strength-3/binary/27-columns/projection/certificates/CASES.md) · [20 tests](proofs/strength-3/binary/27-columns/projection/data/upper27.txt) |
| CAN(3, 21, 2) = CAN(3, 22, 2) = 19 | Reproduction of previously reported bounds using an 18-row exclusion and an explicit 19-row array | [Exclusion](proofs/strength-3/binary/21-columns/marked-extension/certificates/ROBUST.md) · [Construction](proofs/strength-3/binary/22-columns/extension/README.md) · [19 tests](proofs/strength-3/binary/22-columns/extension/data/upper22.txt) |

**Structure at 20 columns.** In every complete 18-row array on 20 binary factors, some two-column setting occurs in exactly three rows. The [structural proof](proofs/strength-3/binary/20-columns/three-point-cell/certificates/STRUCTURE.md) and [example](proofs/strength-3/binary/20-columns/three-point-cell/data/upper20.txt) are included. The minimum of 18 rows was previously known.

**Partial result at 25 columns.** Any 19-row array would have at most six columns with a smaller side of size eight. The [argument](proofs/strength-3/binary/25-columns/partial-projection/certificates/PARTIAL.md) rules out [19 cases](proofs/strength-3/binary/25-columns/partial-projection/certificates/CASES.md) and leaves seven cases undecided. This does not determine CAN(3, 25, 2).

## Mixed factors

The [mixed-array proof](proofs/mixed/ternary-binary/certificates/FAMILY.md) gives exact test counts for families at arbitrary strength with four ternary factors. [Examples and generation](proofs/mixed/ternary-binary/README.md) include optimal 250-test and 1,250-test arrays. Check these results with `python3 -B proofs/mixed/ternary-binary/verify.py`.

## Check a binary result

On Linux with Python 3.10+ and a C++20 compiler such as GCC 14, run from the repository root.

~~~sh
python3 verify.py --columns 26
~~~

The command compiles the checkers in a temporary directory. It uses one worker by default and needs no network access, optimization solver or third-party Python packages.

| Command | Scope |
|---|---|
| `python3 verify.py --columns 26 --direct --second` | Check the full 26-column proof with extra literal comparisons and a second extension algorithm. |
| `python3 verify.py` | Check the 27-column proof and its 18-row lemma, as in the original release. |
| `python3 verify.py --columns 25` | Check the **partial** 25-column result with its 18-row lemma. |
| `python3 verify.py --columns 22` | Check both known results for 21 and 22 columns. |
| `python3 verify.py --only-21` | Rebuild and exhaust the 16,812 frames in the 18-row lemma alone. |
| `python3 -B -m unittest discover -s tests` | Run small checks, including deliberately invalid inputs. |

Add `--output run` to retain the reports in a new directory. Add `--quick` to skip the 18-row exclusion. The [reproduction notes](REPRODUCE.md) explain the resulting conditional checks.

**Assumptions.** The 25-, 26- and 27-column proofs use cited bounds for 14–17 rows. The [sources](SOURCES.md) identify the inputs, prior work, data attribution and AI assistance. No claim of priority, peer review or external acceptance is made.

## How the 26-column lower bound works

1. A hypothetical 19-row suite has either eight or nine entries on the smaller side of each factor. The number of eight-point sides gives 27 cases.
2. On eight points there are 6,704 relevant cut families up to permutation. The verifier checks their completeness and counts the incidences they force.
3. For the cases with few eight-point sides, pairs of rows sharing many small cells are especially restrictive. The verifier generates 13,327 subarrays and checks that none can be extended under the specified conditions. These are local restrictions in the proof.
4. Every case would yield nonnegative counts satisfying explicit inequalities. The verifier reconstructs a weighted sum of them with a lower bound strictly above its upper bound. This excludes all cases. Repeating a row preserves coverage, so smaller sizes are excluded too.
5. The known construction by Christopher Smolen supplies the matching upper bound. [Data and attribution](proofs/strength-3/binary/26-columns/projection/data/README.md)

Proofs are organized by strength, alphabet, number of columns and method. Alternative proofs of a result can coexist in separate method directories.

## License

The project's original code, documentation, certificates and examples are available under the [MIT License](LICENSE). Include the copyright and permission notice when redistributing copies or substantial portions.

Third-party material retains its own terms. The following data from Christopher Smolen's Covering Array Tools and adaptations of those data are distributed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). When reusing them, credit the source, link to the license and indicate changes.

| Data | Source and modifications |
|---|---|
| `upper26.txt` and `star19-control.txt` | [26-column data notes](proofs/strength-3/binary/26-columns/projection/data/README.md) |
| `upper27.txt` | [27-column data notes](proofs/strength-3/binary/27-columns/projection/data/README.md) |

See the [upstream data notice](proofs/strength-3/binary/27-columns/projection/data/LICENSE-DATA.txt) and [research credits](SOURCES.md).
