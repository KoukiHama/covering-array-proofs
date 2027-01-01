# Covering Array Proofs

A collection of computer-assisted proofs about the minimum number of tests needed to cover every interaction of a specified strength.

## Proof index

| Result | What the proof establishes | Method | Files |
|---|---|---|---|
| **CAN(3, 27, 2) = 20** | 27 binary factors require 20 tests for complete three-way coverage. | Projections, row agreement profiles and integer inequalities | [Proof](proofs/strength-3/binary/27-columns/projection/certificates/PROJECTION.md) · [28 cases](proofs/strength-3/binary/27-columns/projection/certificates/CASES.md) · [20 tests](proofs/strength-3/binary/27-columns/projection/data/upper27.txt) |
| CAN(3, 21, 2) ≥ 19 | An 18-test suite cannot cover 21 binary factors. This supplies a lemma for the first result. | Marked row pairs and exhaustive extension | [Proof](proofs/strength-3/binary/21-columns/marked-extension/certificates/ROBUST.md) · [Driver](proofs/strength-3/binary/21-columns/marked-extension/experiments/prove21.py) |

A binary covering array of strength three is a table of zeros and ones. Each row is a test. Choose any three columns and all eight possible settings must occur among the rows. CAN(t, k, v) is the fewest rows for strength t, k columns and v values per column.

## Check the results

On Linux with Python 3.10+ and a C++20 compiler such as GCC 14, run from this directory

~~~sh
python3 verify.py
~~~

The command compiles the checkers in a temporary directory. It uses one worker by default, needs no network access and takes a few minutes on a typical development machine. No optimization solver or third-party Python package is needed.

| Command | Scope |
|---|---|
| `python3 verify.py --quick` | Check the 20-row array and all 28 contradictions, assuming the 18-row lemma. |
| `python3 verify.py --only-21` | Rebuild and exhaust the 16,812 frames in the 18-row lemma. |
| `python3 verify.py --output run` | Run both proofs and retain the reports in a new directory called `run`. |
| `python3 -B tests/test_package.py` | Run nine small checks, including deliberately invalid inputs. |

**Scope.** Even the full replay uses cited covering-array bounds for 14–17 rows. The [sources](SOURCES.md) identify the inputs, the prior work and the AI assistance. The [reproduction notes](REPRODUCE.md) describe the expected output and what remains for mathematical review.

## How to read the 27-column argument

1. The known 20-row construction by Christopher Smolen covers all 23,400 required interactions after one column is removed. [Data and attribution](proofs/strength-3/binary/27-columns/projection/data/README.md)
2. In any hypothetical 19-row suite, every factor has a smaller level set of size eight or nine. This gives 28 possible counts of size-eight factors, from 0 through 27.
3. Each case would produce counts satisfying explicit inequalities. For every case the verifier computes an integer combination that contradicts the possible values of the counts. [Section 7](proofs/strength-3/binary/27-columns/projection/certificates/PROJECTION.md#7-the-exact-contradiction) works through a four-term example.
4. Repeating a test leaves coverage intact. The 19-row exclusion therefore rules out every smaller size.

Proofs are organized by strength, alphabet, number of columns and method. Alternative proofs of the same result can coexist in separate method directories under the same parameter set.
