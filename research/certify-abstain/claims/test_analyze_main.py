"""Unit tests of analyze_main.py with hand-computed values and a smoke run on the pilot records only.
Run: python3 -I test_analyze_main.py
"""
import contextlib
import io
import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import analyze_main as am  # pylint: disable=wrong-import-position

HERE = Path(__file__).resolve().parent
TABLEBENCH = Path("/private/tmp/claude-502/s/343556957718/scratchpad/tablebench_data/TableBench.jsonl")


def rec(arm, claim, verdict, g, source="T", table=None, **extra):
    """A C0 record."""
    return {"arm": arm, "condition": "C0", "id": claim, "claim": claim, "verdict": verdict, "g": g, "source": source,
            "table": table or claim, "claim_kind": None, **extra}


class TauAndAurocTest(unittest.TestCase):
    """Rank statistics against values worked by hand."""

    def test_tau_b(self):
        self.assertAlmostEqual(am.tau_b([1, 2, 3], [1, 3, 2]), 1 / 3)
        self.assertAlmostEqual(am.tau_b([1, 2, 3], [3, 2, 1]), -1.0)
        self.assertTrue(math.isnan(am.tau_b([1, 1, 1], [1, 2, 3])))

    def test_tau_b_ties(self):
        self.assertAlmostEqual(am.tau_b([1, 1, 2], [1, 2, 3]), 2 / (6 ** 0.5))

    def test_auroc(self):
        self.assertAlmostEqual(am.auroc([3, 2], [1, 2]), 0.875)


class PermutationTest(unittest.TestCase):
    """Exact sign-flip p-value."""

    def test_exact(self):
        self.assertAlmostEqual(am.sign_flip_p([1, 1, 1, 1]), 2 / 16)
        self.assertAlmostEqual(am.sign_flip_p([1, -1, 0, 0]), 1.0)

    def test_all_zero(self):
        self.assertEqual(am.sign_flip_p([0, 0]), 1.0)


class H1Test(unittest.TestCase):
    """Accuracy, F1 and J on a case counted by hand."""

    def test_scores(self):
        rows = [rec("A", f"t{i}", v, "true") for i, v in enumerate(["supported"] * 3 + ["undetermined"])]
        rows += [rec("A", f"f{i}", v, "false") for i, v in enumerate(["supported", "contradicted", "contradicted", "undetermined"])]
        frame = am.Frame(rows, draws=5)
        c = {k: sum(v) for k, v in am.h1_vectors(frame, rows).items()}
        s = am.h1_scores(c)
        self.assertAlmostEqual(s["J"], 0.5)
        self.assertAlmostEqual(s["accuracy"], 5 / 8)
        self.assertAlmostEqual(s["F1"], (0.75 + 2 * 1 * 0.5 / 1.5) / 2)

    def test_outside_claims_are_not_in_the_pool(self):
        rows = [rec("A", "o1", "supported", "outside_schema", source="outside"), rec("A", "t1", "supported", "true")]
        frame = am.Frame(rows, draws=2)
        self.assertEqual(sum(am.h1_vectors(frame, rows)["sv"]), 1)


class PairedTest(unittest.TestCase):
    """Paired difference of CW and the cluster handling."""

    def setUp(self):
        self.rows = []
        for i in range(6):
            self.rows.append(rec("A", f"c{i}", "supported" if i < 4 else "contradicted", "false", table=f"tab{i % 3}"))
            self.rows.append(rec("B", f"c{i}", "supported" if i < 1 else "contradicted", "false", table=f"tab{i % 3}"))

    def test_point_difference(self):
        frame = am.Frame(self.rows, draws=200)
        a, b, unmatched = am.aligned(self.rows, "A", "B")
        out = am.paired(frame, a, b, "CW")
        self.assertAlmostEqual(out["diff"], 4 / 6 - 1 / 6)
        self.assertEqual(unmatched, 0)
        self.assertEqual(len(frame.clusters), 3)

    def test_fc_has_bootstrap_p(self):
        frame = am.Frame(self.rows, draws=200)
        a, b, _ = am.aligned(self.rows, "A", "B")
        out = am.paired(frame, a, b, "FC")
        self.assertTrue(0 < out["p"] <= 1)


class DetectorTest(unittest.TestCase):
    """Cutoffs are inclusive at the frozen values."""

    def test_flags(self):
        claims = [rec("S0", f"c{i}", "supported", "false") for i in range(4)]
        scores = {"selfcheck": [{"id": c["id"], "claim": c["claim"], "selfcheck": s} for c, s in zip(claims, [0.7605, 0.7604, 0.9, 0.1])],
                  "minicheck": [{"id": c["id"], "claim": c["claim"], "minicheck": s} for c, s in zip(claims, [0.0907, 0.0908, 0.0, 0.5])]}
        scored, missing = am.detector_flags(claims, scores)
        self.assertEqual(missing, 0)
        self.assertEqual([c["flag_selfcheck"] for c in scored], [True, False, True, False])
        self.assertEqual([c["flag_minicheck"] for c in scored], [True, False, True, False])

    def test_missing_scores_are_counted(self):
        claims = [rec("S0", "c0", "supported", "false")]
        scored, missing = am.detector_flags(claims, {"selfcheck": [], "minicheck": []})
        self.assertEqual((len(scored), missing), (0, 1))


class JoinAndValidateTest(unittest.TestCase):
    """The table join for set T and the stop on bad records."""

    def test_attach_sets_tables_and_kinds(self):
        t = am.attach([{"id": "q1", "kind": "decided"}], "T", lambda i: "hash-" + i)
        o = am.attach([{"id": "q1", "kind": "missing_column", "table": "x"}], "outside")
        self.assertEqual((t[0]["table"], t[0]["claim_kind"]), ("hash-q1", None))
        self.assertEqual((o[0]["table"], o[0]["claim_kind"]), ("x", "missing_column"))

    def test_validate_stops(self):
        with self.assertRaises(SystemExit):
            am.validate([{"arm": "S0"}], "x")
        with self.assertRaises(SystemExit):
            am.validate([rec("S0", "c", "maybe", "true")], "x")


class ConditionTest(unittest.TestCase):
    """C1 counts only effective corruption."""

    def test_effective_only(self):
        rows = [rec("A", "c1", "contradicted", "false"), rec("A", "c2", "contradicted", "false")]
        for r, eff, v in ((("c1", True, "supported")), ("c2", False, "supported")):
            rows.append({**rec("A", r, v, "false"), "condition": "C1", "corruption_effective": eff})
        out = am.condition_report(rows, ["A"])[0]
        self.assertEqual((out["effective_false"], out["cw_c0"], out["cw_c1"]), (1, 0, 1))
        self.assertEqual((out["certified_c1"], out["certified_on_effective"]), (2, 1))


class S0rTest(unittest.TestCase):
    """Truncation handling and the B17 reading rule."""

    def setUp(self):
        self.rows = []
        for i in range(10):
            verdict = "supported" if i < 2 else "contradicted"
            self.rows.append(rec("S0r", f"c{i}", "undetermined" if i in (8, 9) else verdict, "false", table=f"t{i}",
                                 kind="truncated" if i in (8, 9) else "answered"))
            self.rows.append(rec("S4", f"c{i}", "supported" if i == 9 else "contradicted", "false", table=f"t{i}", kind="decided"))

    def test_truncated_detection(self):
        self.assertEqual(sum(am.is_truncated(r) for r in self.rows), 2)
        outside = {**rec("S0r", "x", "undetermined", "outside_schema", source="outside"), "kind": "missing_column", "arm_kind": "truncated"}
        self.assertTrue(am.is_truncated(outside))

    def test_sensitivity_removes_claims_from_both_arms(self):
        frame = am.Frame(self.rows, draws=20)
        out = am.truncation_sensitivity(frame, self.rows, ("S4",))
        cw = next(r for r in out if r["metric"] == "CW")
        self.assertEqual((cw["claims_kept"], cw["claims_removed"]), (8, 2))
        self.assertAlmostEqual(cw["diff"], 2 / 8 - 0)

    def test_reading_rule(self):
        def row(arm, group, rate, low, high):
            return {"arm": arm, "group": group, "rate": rate, "low": low, "high": high}
        table = [row("S0r", "pooled N", 0.1, 0.05, 0.15), row("S4", "pooled N", 0.12, 0.08, 0.2),
                 row("S0r", "pooled true", 0.5, 0.4, 0.6), row("S4", "pooled true", 0.4, 0.3, 0.5)]
        self.assertTrue(am.reading_rule(table).startswith("not separable"))
        table[0].update(low=0.3, high=0.4, rate=0.35)
        table[1].update(low=0.0, high=0.05, rate=0.02)
        self.assertEqual(am.reading_rule(table), "S4 certifies fewer wrong claims than S0r")


@unittest.skipUnless(TABLEBENCH.exists(), "TableBench file not present")
class PilotSmokeTest(unittest.TestCase):
    """The script runs end to end on the pilot records. Main-run files are never read here."""

    def test_pilot_run(self):
        args = type("A", (), {"tablebench": str(TABLEBENCH), "t": [str(HERE / "pilot_run_v1.jsonl")], "outside": None, "seth": None})()
        records = am.load_all(args)
        self.assertTrue(all(r["table"] for r in records))
        self.assertEqual(len(records), 1398)
        frame = am.Frame(records, draws=50)
        results = am.family(frame, records, am.ARMS)
        self.assertEqual(len(results), 15 * 5)
        with contextlib.redirect_stdout(io.StringIO()):
            am.show("t", am.condition_report(records))
        out = am.h1(frame, records)
        self.assertEqual(set(out["scores"]), set(am.TAU_ARMS))


if __name__ == "__main__":
    unittest.main()
