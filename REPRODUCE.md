# Reproducing the computations

Use Linux, Python 3.10 or later and a C++20 compiler. The tested configuration used Python 3.12.14 and g++ 14.2.0 on x86-64 Linux. The programs use POSIX resource reporting. Allow about 1 GiB of available memory per worker and 50 MiB for generated files. Use a temporary filesystem on which locally compiled executables can run. Set `CXX` to a compiler executable if it is not `g++`.

## Original 27-column run

~~~sh
sha256sum --check SHA256SUMS
python3 -B -m unittest discover -s tests
python3 verify.py --output run
~~~

The directory `run` must be new. Omit `--output run` to discard temporary files automatically. `-j 2` schedules two workers during the extension search. The optional `--native` adds `-march=native`. The default compile flags are `-std=c++20 -O3`. Leave assertions enabled. Neither random seeds nor optimizer tolerances enter these computations.

A successful default run ends with

~~~text
18 x 21 exclusion: all 16,812 frames checked.
PASS: CAN(3,27,2) = 20, using the cited bounds for 14-17 rows.
~~~

The elapsed time follows this line. Treat any failed assertion, nonzero exit, missing block, compiler failure or interrupted run as inconclusive.

## What to compare at 27 columns

| Report | Invariant |
|---|---|
| `run/projection/complete.json` | 23,400 interactions, 28 cases, 8,702 terms. The minimum gap is 31,758,742 at h = 17. |
| `run/projection/flags5.txt` | 26 graph classes, 1,221,759 labelled edge sets, 2,729 distinct profiles |
| `run/projection/flags6.txt` | 68 graph classes, 90,858,768 labelled edge sets, 13,182 distinct profiles |
| `run/extension/complete.json` | 9 frame families, 16,812 exact frames, 2,136 search blocks, 0 solutions and 0 root symmetry cuts |
| `run/extension/pieces.jsonl` | One row per block, with half-open intervals and search counters. Order may vary with parallelism. |
| `run/extension/positive.txt` | An 18-row, 20-column positive control, checked by literal projection |

The reports include local compiler information, source digests and resource measurements. On a one-worker test run with portable flags the projection stage took about 12 seconds and the 18-row stage about 202 seconds. Peak child memory was approximately 245 MiB and 519 MiB, respectively. Timings depend on the hardware and competing work.

## Inspect the arithmetic separately

After the full run, recalculate every selected inequality from the regenerated profiles without compiling again.

~~~sh
proof=proofs/strength-3/binary/27-columns/projection
python3 -I "$proof/experiments/recount27.py" --profiles run/projection
~~~

This command trusts the supplied profile lists. The full verifier rebuilds them and checks both graph partitions before it uses them. The full verifier also generates the 21-column frames afresh. No search logs serve as proof inputs.

## Checking the 26-column result

~~~sh
python3 verify.py --columns 26 --direct --second --output run26
python3 verify.py --columns 22 --quick --from-prefix run26/projection26
~~~

The first command checks the construction, all 27 lower-bound cases and the 18-row lemma. It compiles an additional extension program for `--second`. The prefix generator is shared. The `--direct` option adds explicit tests of triples to the primary graph comparison. These cross-checks increase the running time. For a basic replay of the same claim omit both switches. Add `--quick` to assume the 18-row bound instead of rechecking it. No switch reruns the cited classifications for 14–17 rows.

| Report in `run26` | Expected invariant |
|---|---|
| `projection26/complete.json` | 20,800 interactions, 6,704 cut orbits, 218,192,464 labelled families, 27 positive gaps with minimum 574,768,580,450 at h = 7, 98,218 multipliers |
| `projection26/flags5.txt` and `flags6.txt` | 22,947 and 13,182 profiles, with up to two short columns in the generation step |
| `projection26/input5.txt` and `input4.txt` | 3,389 and 9,938 sorted records |
| `projection26/link5.jsonl` and `link4.jsonl` | 373,994,919 and 911,510,818 graph comparisons. No hit and no cutoff. |
| `independent26/complete.json` with `--second` | 13,327 decisions, 7,526,997 and 2,043,036 search nodes for five and four marks respectively. The second graph is larger on 1,297 five-mark records. |
| `extension/complete.json` unless `--quick` | 16,812 frames, no solution |

A native-flag test of the basic 26-column calculation took about 295 CPU seconds for the projection and extension decisions, before adding the 18-row lemma. The peak child resident set was about 274 MiB. For the additional checks allow more time. The verifier compares profile and prefix hashes and rebuilds the integer coefficients from combinatorial counts.

To repeat just the arithmetic or the alternative extension check with previously generated inputs, run the following from the root. The last command requires a new output directory.

~~~sh
proof=proofs/strength-3/binary/26-columns/projection
python3 -I "$proof/experiments/recount26.py" --profiles run26/projection26
python3 -B "$proof/experiments/second26.py" run26/projection26 repeat26
~~~

## The partial 25-column result

~~~sh
python3 verify.py --columns 25 --output run25
~~~

Check `run25/partial25/complete.json` for 15,596 cut orbits and 539,687,680 labelled families. The 19 cases h = 25 through 7 use 84,933 multipliers. The minimum gap is 96,164,820,120 at h = 10. No extension bounds for k = 26 enter this computation. The projection portion took about 31 CPU seconds in a native-flag run. The output does not establish the minimum number of rows at k = 25.

## Previously reported exact values at 21 and 22 columns

~~~sh
python3 verify.py --columns 22
~~~

The command checks both upper bounds directly, then rules out 18 rows for 21 columns. With `--quick` it checks only the 19-row witnesses. The optional `--from-prefix` command above reconstructs the saved witness from the 26-column enumeration.

## The 20-column structural lemma

~~~sh
python3 -B proofs/strength-3/binary/20-columns/three-point-cell/experiments/twenty_bound.py
~~~

Check for 55 distance triples and the four thresholds in the [proof](proofs/strength-3/binary/20-columns/three-point-cell/certificates/STRUCTURE.md). Its literal witness has 9,120 interactions and 20 three-point cells. The lemma concerns the existence of at least one such cell in every complete 18 × 20 array. The number 20 describes this particular witness.

## Mixed covering arrays

~~~sh
python3 -B proofs/mixed/ternary-binary/verify.py
~~~

The [mixed-array instructions](proofs/mixed/ternary-binary/README.md) give the expected counts and an example of test generation. The mixed result has no dependency on any binary strength-three exclusion or any of the 14–17 row bounds.

## Review boundary

The driver checks finite enumerations and integer arithmetic. A reader should also examine the reduction to the marked frames, the coverage of the profile generator, the counting identities, the symmetry arguments and the [cited smaller bounds](SOURCES.md). The hash list detects changes relative to this copy. It does not authenticate authorship or establish mathematical correctness.
