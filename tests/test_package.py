"""Small positive and negative controls. Run with python3 -B tests/test_package.py."""

import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parents[1]
BINARY = ROOT / "proofs" / "strength-3" / "binary"
PROJ = BINARY / "27-columns" / "projection"
FRAME = BINARY / "21-columns" / "marked-extension"
sys.path[:0] = [str(PROJ / "experiments"), str(FRAME / "experiments")]
import recount27
import robust_bound
import verify27


class Controls(unittest.TestCase):
    def setUp(self):
        work = TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.path = Path(work.name)

    def test_witness(self):
        self.assertEqual(verify27.upper(), 23400)

    def test_duplicate_column_fails(self):
        rows = (PROJ / "data/upper27.txt").read_text().splitlines()
        file = self.path / "invalid.txt"
        file.write_text("".join(r[:-1] + r[0] + "\n" for r in rows))
        with self.assertRaises(AssertionError):
            verify27.upper(file)

    def test_missing_graph_fails(self):
        graphs = PROJ / "certificates/marks19.txt"
        self.assertEqual(verify27.checkgraphs(graphs, 5)["graphs"], 26)
        self.assertEqual(verify27.checkgraphs(graphs, 6)["graphs"], 68)
        file = self.path / "incomplete.txt"
        lines = graphs.read_text().splitlines()
        lines.remove(next(t for t in lines if t.startswith("5 ")))
        file.write_text("\n".join(lines))
        with self.assertRaises(AssertionError):
            verify27.checkgraphs(file, 5)

    def test_change_integer_multiplier_fails(self):
        certs = PROJ / "certificates/p27"
        self.assertEqual(recount27.check_case(certs, 27)["gap"], 98102637)
        file = self.path / "k27-h27.json"
        obj = json.loads((certs / file.name).read_text())
        key = next(iter(obj["proposal"]))
        obj["proposal"][key] += 1
        file.write_text(json.dumps(obj))
        with self.assertRaises(AssertionError):
            recount27.check_case(self.path, 27)

    def test_illegal_sign_fails(self):
        with self.assertRaises(AssertionError):
            recount27.Recount(27).prove({'["short",-1]': 1})

    def test_no_floating_weights(self):
        with self.assertRaises(AssertionError):
            recount27.Recount(27).prove({'["short",1]': 0.5})

    def test_case_list_and_gaps(self):
        certs = PROJ / "certificates/p27"
        cases = [json.loads((certs / f"k27-h{h}.json").read_text()) for h in range(28)]
        self.assertEqual([c["h"] for c in cases], list(range(28)))
        self.assertEqual(sum(len(c["proposal"]) for c in cases), 8702)
        self.assertTrue(all(c["floor"] - c["rhs"] == c["gap"] > 0 for c in cases))

    def test_classification(self):
        result = robust_bound.algebra()
        self.assertEqual(result["tables"], 46)
        self.assertEqual(result["distance_triples"], 59)

    def test_assertions_required(self):
        p = subprocess.run([sys.executable, "-O", "-B", ROOT / "verify.py", "--quick"],
                           text=True, capture_output=True)
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("assertions", p.stderr)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Do not disable assertions.")
    unittest.main(verbosity=2)
