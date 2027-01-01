"""Replay the covering-array proofs. Requires Linux, Python >=3.10 and a C++20 compiler."""

import argparse
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import monotonic

ROOT = Path(__file__).resolve().parent
BINARY = ROOT / "proofs" / "strength-3" / "binary"
SMALL = BINARY / "21-columns" / "marked-extension"
LARGE = BINARY / "27-columns" / "projection"


def run_driver(driver, out, *args):
    print(f"\nChecking {driver.relative_to(ROOT)}", flush=True)
    # Ignore environment flags that would disable Python assertions.
    subprocess.run([sys.executable, "-E", "-s", "-B", driver, out, *args],
                   check=True, cwd=driver.parents[1])
    return json.loads((out / "complete.json").read_text(encoding="utf-8"))


def run(args, out):
    start = monotonic()
    flags = ["--native"] if args.native else []
    if not args.only_21:
        record = run_driver(LARGE / "experiments" / "verify27.py", out / "projection", *flags)
        audit = record["recount"]
        gaps = [c["gap"] for c in audit["cases"]]
        assert len(gaps) == 28 and min(gaps) > 0 and record["upper"] == 23400
        print(f"20 x 27 witness: 23,400/23,400 interactions. "
              f"{len(gaps)} cases, {audit['terms']:,} terms, smallest gap {min(gaps):,}.",
              flush=True)
    if not args.quick:
        record = run_driver(SMALL / "experiments" / "prove21.py", out / "extension",
                            "--jobs", str(args.jobs), *flags)
        assert record["totals"]["done"] == 16812 and record["totals"]["found"] == 0
        assert not record["root_filter"]
        print("18 x 21 exclusion: all 16,812 frames checked.", flush=True)
    if args.only_21:
        print("Only the 18 x 21 exclusion was checked.")
    elif args.quick:
        print("Conditional check passed. This run assumed the 18-row bound and the cited smaller bounds.")
    else:
        print("PASS: CAN(3,27,2) = 20, using the cited bounds for 14-17 rows.")
    print(f"Elapsed: {monotonic() - start:.2f} s")


def main():
    if not __debug__:
        raise SystemExit("Run without -O. This verification requires assertions.")
    if sys.version_info < (3, 10):
        raise SystemExit("Python 3.10 or newer is required.")
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--quick", action="store_true",
                      help="only check the 27-column proof, assuming the 18-row bound")
    mode.add_argument("--only-21", action="store_true",
                      help="only check the 18-row exclusion on 21 columns")
    parser.add_argument("-j", "--jobs", type=int, default=1,
                        help="worker count for the 18-row exclusion (default 1)")
    parser.add_argument("--native", action="store_true", help="compile with -march=native")
    parser.add_argument("--output", type=Path, help="keep the reports in a new directory")
    args = parser.parse_args()
    if args.jobs < 1:
        parser.error("--jobs must be positive")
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
