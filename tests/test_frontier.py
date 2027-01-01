"""Controls for the 22-, 25- and 26-column checks. Run without Python -O."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import verify

sys.path[:0] = [str(d / "experiments") for d in (verify.PARTIAL, verify.TWENTY_SIX)]
import recount25
import recount26
import verify26


def certificate(k, h):
    folder = verify.PARTIAL if k == 25 else verify.TWENTY_SIX
    file = folder / "certificates" / f"p{k}" / f"k{k}-h{h}.json"
    return json.loads(file.read_text(), object_pairs_hook=recount26.common.unique_pairs)


class ProofControls(unittest.TestCase):
    def test_upper(self):
        self.assertEqual(verify.check_22(), [10640, 12320])
        rows = (verify.TWENTY_SIX / "data" / "upper26.txt").read_text().splitlines()
        self.assertEqual(len(rows), 20)
        self.assertEqual([r[:26] for r in (verify.LARGE / "data" / "upper27.txt").read_text().splitlines()],
                         rows)
        self.assertEqual(sum(len({(r[i], r[j], r[k]) for r in rows})
                             for i in range(26) for j in range(i) for k in range(j)), 20800)

    def test_duplicate_fails(self):
        with TemporaryDirectory() as tmp:
            bad = Path(tmp) / "bad.txt"
            bad.write_text("".join(s[:-1] + s[0] + "\n" for s in verify.WITNESS.read_text().splitlines()))
            with self.assertRaises(AssertionError):
                verify.check_22(bad)

    def test_orbit_counts(self):
        file = verify.TWENTY_SIX / "certificates" / "marks19.txt"
        self.assertEqual([verify26.checkgraphs(file, q)["graphs"] for q in (4, 5, 6)], [11, 26, 68])

    def test_dimension_isolation(self):
        self.assertEqual(recount25.core.common.K, 25)
        self.assertEqual(recount26.common.K, 26)
        self.assertEqual(recount25.core.common.LIMIT[1], 25)
        self.assertEqual(recount26.common.LIMIT[1], 26)

    def test_cases(self):
        for k, first, total, gap in [(25, 7, 84933, 96164820120), (26, 0, 98218, 574768580450)]:
            data = [certificate(k, h) for h in range(first, k + 1)]
            self.assertEqual([d["h"] for d in data], list(range(first, k + 1)))
            self.assertEqual(sum(len(d["proposal"]) for d in data), total)
            self.assertTrue(all(d["gap"] == d["floor"] - d["rhs"] for d in data))
            self.assertEqual(min(d["gap"] for d in data), gap)

    def test_arithmetic_and_tampering(self):
        for k, model in [(25, recount25.Check25), (26, recount26.Replay)]:
            d = certificate(k, k)
            checker = model(k)
            answer = checker.prove(d["proposal"])
            self.assertTrue(answer["gap"] > 0 and all(d[t] == v for t, v in answer.items()))
            prop = d["proposal"].copy()
            prop[next(iter(prop))] = 0
            with self.assertRaises(AssertionError):
                checker.prove(prop)

    def test_short_incidence_bound(self):
        model = recount25.Check25(7)
        for m in range(2, 10):
            coeffs, rhs = model.coefficient(("SYshort", 9, m))
            self.assertEqual(rhs, 0)
            self.assertEqual(coeffs["SE", 9, m, 1], 1 - min(7, m))
            for u in range(min(m, 7) + 1):
                self.assertLessEqual(u * (u - 1) + coeffs["SE", 9, m, 1] * u, 0)
                for z in range(1, min(7, m)):
                    self.assertGreaterEqual(u * (u - 1) - 2 * z * u + z * (z + 1), 0)
        with self.assertRaises(AssertionError):
            model.prove({'[["tangent",9,3,1],1]': 1})
        with self.assertRaises(AssertionError):
            model.prove({'[["limit_m",9,3,3],1]': 1})


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Do not disable assertions.")
    unittest.main(verbosity=2)
