"""Check the two literal mixed arrays, the ten-row bound and four translation lists."""
from contextlib import redirect_stdout
from io import StringIO
from itertools import combinations
import json
from math import prod
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "experiments"))
import family_verify as fixed
import shift_verify as shifts


def capture(function, *args):
    with redirect_stdout(StringIO()) as stream:
        function(*args)
    return json.loads(stream.getvalue())


def literal(rows, levels, strength):
    assert all(len(row) == len(levels) and all(0 <= x < y for x, y in zip(row, levels))
               for row in rows)
    total = 0
    for projection in combinations(range(len(levels)), strength):
        words = {tuple(row[j] for j in projection) for row in rows}
        count = prod(levels[j] for j in projection)
        assert len(words) == count
        total += count
    return total


def check():
    assert __debug__
    limits = capture(fixed.cell_capacity)
    assert (limits["eligible"], limits["ordered"], limits["maximum"]) == (24, 136, 6)
    print("Ten rows and four ternary columns: maximum six binary columns.", flush=True)
    for r, m, n, projections, count in [(2, 6, 250, 495, 29587), (3, 3, 1250, 252, 85359)]:
        path = HERE / "data" / "mixed" / ("base" + "5" * r + ".txt")
        report = capture(fixed.verify, path, [5] * r, m)
        maximum = report["maximum"]
        assert (maximum["tests"], maximum["factors"], maximum["total"]) == (n, projections, count)
        levels = [5] * r + [3] * 4 + [2] * m
        assert literal(fixed.read(path), levels, r + 2) == count
        print(f"Strength {r+2}: {n:,} tests, {projections} projections, {count:,} interactions.",
              flush=True)

    expected = {
        (5, 1): [10, 50, 122, 162],
        (6, 4): [10, 60, 210, 536, 976, 1224, 1296],
        (7, 6): [10, 70, 280, 830, 1916, 3442, 4682, 5120, 5184],
        (8, 6): [10, 80, 350, 1094, 2533, 4210, 5081, 5181, 5184],
    }
    for (steps, binary), sizes in expected.items():
        file = HERE / "certificates" / f"shift-{steps}-{binary}.json"
        result = capture(shifts.proof, file)
        assert (result["minimum"], result["binary"]) == (steps, binary)
        assert [v["distinct"] for v in result["log"]] == sizes
        assert [v["pure"] for v in result["log"][:3]] == [54, 108, 81]
        print(f"{steps} shifts, {binary} binary factors: {sizes}", flush=True)

    with TemporaryDirectory() as directory:
        for steps, m, high, bits in [(6, 4, [6, 7], 4), (5, 1, [5, 5], 0), (7, 6, [8], 2)]:
            file = HERE / "certificates" / f"shift-{steps}-{m}.json"
            output = Path(directory) / f"example-{bits}.txt"
            shifts.example(file, high, bits, output)
            rows = [tuple(map(int, l.split())) for l in output.read_text().splitlines()]
            assert len(rows) == prod(high) * (10 if bits else 9)
            levels = high + [3] * 4 + [2] * bits
            report = fixed.check(rows, levels, len(high) + 2)
            assert literal(rows, levels, len(high) + 2) == report["total"]
            print(f"Example {levels}: {len(rows)} tests, {report['total']:,} interactions.")
    print("PASS: the finite inputs for the mixed-array proof have been checked.")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O. Assertions are required.")
    check()
