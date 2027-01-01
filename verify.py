"""Replay the covering-array proofs. Requires Linux, Python >=3.10 and a C++20 compiler."""

import argparse
import itertools
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import monotonic

ROOT = Path(__file__).resolve().parent
BINARY = ROOT / "proofs" / "strength-3" / "binary"
SMALL = BINARY / "21-columns" / "marked-extension"
WITNESS = BINARY / "22-columns" / "extension" / "data" / "upper22.txt"
PARTIAL = BINARY / "25-columns" / "partial-projection"
TWENTY_SIX = BINARY / "26-columns" / "projection"
LARGE = BINARY / "27-columns" / "projection"


def run_driver(driver, out, *args, source=None):
    print(f"\nChecking {driver.relative_to(ROOT)}", flush=True)
    # Ignore environment flags that would disable Python assertions.
    inputs = [] if source is None else [source]
    subprocess.run([sys.executable, "-E", "-s", "-B", driver, *inputs, out, *args],
                   check=True, cwd=driver.parents[1])
    return json.loads((out / "complete.json").read_text(encoding="utf-8"))


def check_22(path=WITNESS):
    rows = path.read_text(encoding="ascii").splitlines()
    assert len(rows) == 19 and all(len(s) == 22 and set(s) <= set("01") for s in rows)
    words = set(itertools.product("01", repeat=3))
    covered = [0, 0]
    for i, j, k in itertools.combinations(range(22), 3):
        assert {(r[i], r[j], r[k]) for r in rows} == words
        covered[0] += 8 * (k < 21)
        covered[1] += 8
    assert covered == [10640, 12320]
    return covered


def recover_22(prefix, out, native):
    records = prefix.resolve() / "input5.txt"
    data = records.read_text(encoding="ascii").splitlines()[26].split()
    assert data[:2] == ["R", "10"] and len(data) == 19
    order = [8, 2, 6, 5, 0, 1, 7, 3, 9, 4]
    values = [int(s) for s in data[2:]]
    assert all(0 <= x < 1024 for x in values)
    converted = sorted(sum(((x >> i) & 1) << v for i, v in enumerate(order)) for x in values)
    control = (TWENTY_SIX / "data" / "star19-control.txt").read_text().split()
    assert ["R", "10", *map(str, converted)] == control
    exe = out / "recover22"
    flags = ["-march=native"] if native else []
    subprocess.run([os.environ.get("CXX", "g++"), "-O3", "-std=c++20", *flags,
                    TWENTY_SIX / "src" / "link19.cpp", "-o", exe], check=True)
    result = json.loads(subprocess.check_output([exe, records, "22", "26", "27", "1", "0"]))
    assert result["case"] == 26 and result["hit"] == 1 and result["cut"] == 0
    columns = result["witness"]
    assert len(columns) == 22 and all(0 <= x < 1 << 19 for x in columns)
    text = "".join("".join(str((x >> i) & 1) for x in columns) + "\n" for i in range(19))
    assert text.encode("ascii") == WITNESS.read_bytes()
    (out / "recovered22.txt").write_text(text, encoding="ascii")
    print("Recovered the 19 x 22 witness from catalogue record 26.", flush=True)


def cases(record, k, first, terms, gap):
    audit = record["arithmetic"]
    assert [r["h"] for r in audit["cases"]] == list(range(k, first - 1, -1))
    assert audit["terms"] == terms and min(c["gap"] for c in audit["cases"]) == gap
    print(f"{k} columns: {k-first+1} cases, {terms:,} terms, smallest gap {gap:,}.", flush=True)


def run(args, out):
    start = monotonic()
    flags = ["--native"] if args.native else []
    target = 21 if args.only_21 else (args.columns or 27)
    if target == 27:
        record = run_driver(LARGE / "experiments" / "verify27.py", out / "projection", *flags)
        audit = record["recount"]
        gaps = [c["gap"] for c in audit["cases"]]
        assert len(gaps) == 28 and min(gaps) > 0 and record["upper"] == 23400
        print(f"20 x 27 witness: 23,400/23,400 interactions. "
              f"{len(gaps)} cases, {audit['terms']:,} terms, smallest gap {min(gaps):,}.",
              flush=True)
    if target == 26:
        folder = out / "projection26"
        checks = ["--direct"] if args.direct else []
        record = run_driver(TWENTY_SIX / "experiments" / "verify26.py", folder, *flags, *checks)
        assert record["covered"] == 20800
        cases(record, 26, 0, 98218, 574768580450)
        if args.second:
            second = run_driver(TWENTY_SIX / "experiments" / "second26.py",
                                out / "independent26", *flags, source=folder)
            assert second["lines"] == 13327
            print("Second extension algorithm checked all 13,327 shared inputs.", flush=True)
    if target == 25:
        record = run_driver(PARTIAL / "experiments" / "partial25.py", out / "partial25", *flags)
        cases(record, 25, 7, 84933, 96164820120)
    if target == 22:
        if args.from_prefix:
            recover_22(args.from_prefix, out, args.native)
        check_22()
        print("19-row witnesses: 10,640/10,640 on 21 columns and 12,320/12,320 on 22.")
    if not args.quick:
        record = run_driver(SMALL / "experiments" / "prove21.py", out / "extension",
                            "--jobs", str(args.jobs), *flags)
        assert record["totals"]["done"] == 16812 and record["totals"]["found"] == 0
        assert not record["root_filter"]
        print("18 x 21 exclusion: all 16,812 frames checked.", flush=True)
    if target == 25:
        print("Partial result only: the case h >= 7 is excluded. No decision for h = 0 through 6.")
    if target == 21:
        print("Only the 18 x 21 exclusion was checked.")
    elif target == 22:
        print("Upper bounds checked." if args.quick else "PASS: CAN(3,21,2) = CAN(3,22,2) = 19.")
    elif args.quick:
        print("Conditional check passed. This run assumed the 18-row bound and the cited smaller bounds.")
    elif target != 25:
        print(f"PASS: CAN(3,{target},2) = 20, using the cited bounds for 14-17 rows.")
    print(f"Elapsed: {monotonic() - start:.2f} s")


def main():
    if not __debug__:
        raise SystemExit("Run without -O. This verification requires assertions.")
    if sys.version_info < (3, 10):
        raise SystemExit("Python 3.10 or newer is required.")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--quick", action="store_true",
                        help="skip the 18-row exclusion and check the selected result conditionally")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--only-21", action="store_true", help="only check the 18-row exclusion")
    mode.add_argument("--columns", type=int, choices=(22, 25, 26, 27),
                      help="select a proof (default 27, partial result at 25)")
    parser.add_argument("--direct", action="store_true", help="literal graph checks for 26 columns")
    parser.add_argument("--second", action="store_true", help="repeat 26-column extension decisions")
    parser.add_argument("--from-prefix", type=Path, help="recover the 22-column witness from a 26 run")
    parser.add_argument("-j", "--jobs", type=int, default=1,
                        help="worker count for the 18-row exclusion (default 1)")
    parser.add_argument("--native", action="store_true", help="compile with -march=native")
    parser.add_argument("--output", type=Path, help="keep the reports in a new directory")
    args = parser.parse_args()
    if args.jobs < 1:
        parser.error("--jobs must be positive")
    if args.quick and args.only_21:
        parser.error("--only-21 requires the 18-row exclusion")
    if (args.direct or args.second) and args.columns != 26:
        parser.error("--direct and --second require --columns 26")
    if args.from_prefix and args.columns != 22:
        parser.error("--from-prefix requires --columns 22")
    if args.output is None:
        with TemporaryDirectory(prefix="covering-array-proofs-") as work:
            run(args, Path(work))
    else:
        out = args.output.resolve()
        if out.exists():
            parser.error("--output must name a directory that does not yet exist")
        out.mkdir(parents=True)
        run(args, out)


if __name__ == "__main__":
    main()
