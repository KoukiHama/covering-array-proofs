# Reproducing the computations

Use Linux, Python 3.10 or later and a C++20 compiler. The tested configuration used Python 3.12.14 and g++ 14.2.0 on x86-64 Linux. The programs use POSIX resource reporting. Allow about 1 GiB of available memory per worker and 50 MiB for generated files. Use a temporary filesystem on which locally compiled executables can run. Set `CXX` to a compiler executable if it is not `g++`.

## From an unpacked copy

~~~sh
sha256sum --check SHA256SUMS
python3 -B tests/test_package.py
python3 verify.py --output run
~~~

The directory `run` must be new. Omit `--output run` to discard temporary files automatically. `-j 2` schedules two workers during the extension search. The optional `--native` adds `-march=native`. The default compile flags are `-std=c++20 -O3`. Leave assertions enabled. Neither random seeds nor optimizer tolerances enter these computations.

A successful full run ends with

~~~text
18 x 21 exclusion: all 16,812 frames checked.
PASS: CAN(3,27,2) = 20, using the cited bounds for 14-17 rows.
~~~

The elapsed time follows this line. Treat any failed assertion, nonzero exit, missing block, compiler failure or interrupted run as inconclusive.

## What to compare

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

## Review boundary

The driver checks finite enumerations and integer arithmetic. A reader should also examine the reduction to the marked frames, the coverage of the profile generator, the counting identities, the symmetry arguments and the [cited smaller bounds](SOURCES.md). The hash list detects changes relative to this copy. It does not authenticate authorship or establish mathematical correctness.
