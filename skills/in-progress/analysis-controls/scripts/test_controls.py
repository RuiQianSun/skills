"""Tests for checks.py, gate.py and record.py. Run: python3 test_controls.py

Each check is shown failing on a broken result and passing on a clean one.
"""
import csv, json, subprocess, sys, tempfile, unittest
from pathlib import Path

HERE = Path(__file__).parent
ROWS = [["store", "month", "sales", "grade"]] + [[s, f"2025-{m:02d}", str(100 + m), "A"] for s in ("s1", "s2") for m in range(1, 13)] \
    + [[s, f"2024-{m:02d}", str(98 + m), "A"] for s in ("s1", "s2") for m in range(1, 13)]
TOTAL_2025 = sum(100 + m for m in range(1, 13)) * 2


def spec(**over):
    s = {"request": "test", "result": "result.csv",
         "headline": {"label": "2025 sales", "column": "sales", "filter": {}},
         "reconcile": [{"column": "sales", "filter": {}, "trusted_total": TOTAL_2025 + sum(98 + m for m in range(1, 13)) * 2, "tolerance_pct": 0.1, "source": "ledger"}],
         "grain": ["store", "month"],
         "row_count": {"min": 48, "max": 48},
         "completeness": {"column": "month", "expected": [f"{y}-{m:02d}" for y in (2024, 2025) for m in range(1, 13)], "per": "store"},
         "ranges": {"sales": {"min": 0}},
         "quality": {"column": "grade", "worst_allowed": "D", "label": ["store", "month"]},
         "no_future": {"column": "month", "as_of": "2025-12"},
         "benchmark": {"value": "sales", "period": "month", "entity": "store", "lag": 12, "max_change_pct": 20}}
    s.update(over)
    return s


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.req = Path(self.tmp.name) / "requests" / "r1"
        self.req.mkdir(parents=True)

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, rows=ROWS, **over):
        with open(self.req / "result.csv", "w", newline="") as f:
            csv.writer(f).writerows(rows)
        (self.req / "checks.json").write_text(json.dumps(spec(**over)))

    def checks(self):
        p = subprocess.run([sys.executable, str(HERE / "checks.py"), str(self.req / "checks.json")], capture_output=True, text=True)
        return p.returncode, p.stdout + p.stderr

    def gate(self):
        p = subprocess.run([sys.executable, str(HERE / "gate.py"), str(self.req.parent)], capture_output=True, text=True)
        return p.returncode, p.stdout + p.stderr


class ChecksTests(Base):
    def test_clean_result_passes(self):
        self.write()
        code, out = self.checks()
        self.assertEqual(code, 0, out)
        self.assertIn("All checks that ran passed", out)

    def test_reconciliation_catches_a_dropped_row(self):
        self.write(ROWS[:-1], row_count={"min": 47, "max": 48}, completeness={"column": "month", "expected": ["2025-01"]})
        code, out = self.checks()
        self.assertEqual(code, 1)
        self.assertIn("**FAIL** | result", out.replace("reconcile sales to ledger | ", ""))

    def test_grain_catches_join_fan_out(self):
        self.write(ROWS + [ROWS[1]], row_count={"min": 0, "max": 99})
        code, out = self.checks()
        self.assertEqual(code, 1)
        self.assertIn("1 duplicate keys", out)

    def test_completeness_catches_a_missing_store_month(self):
        rows = [r for r in ROWS if not (r[0] == "s2" and r[1] == "2025-06")]
        self.write(rows, row_count={"min": 0, "max": 99}, reconcile=[])
        code, out = self.checks()
        self.assertEqual(code, 1)
        self.assertIn("1 entity-period gaps", out)

    def test_blank_is_not_zero(self):
        rows = [list(r) for r in ROWS]
        rows[5][2] = ""
        self.write(rows, reconcile=[])
        code, out = self.checks()
        self.assertEqual(code, 1)
        self.assertIn("1 blank", out)

    def test_future_rows_are_caught(self):
        self.write(ROWS + [["s1", "2026-01", "5", "A"]], row_count={"min": 0, "max": 99}, reconcile=[], completeness={"column": "month", "expected": []})
        code, out = self.checks()
        self.assertEqual(code, 1)
        self.assertIn("1 rows after the as-of date", out)

    def test_benchmark_flags_a_jump_until_an_exception_is_approved(self):
        rows = [list(r) for r in ROWS]
        jump = next(r for r in rows if r[0] == "s1" and r[1] == "2025-03")
        jump[2] = "300"
        self.write(rows, reconcile=[])
        code, out = self.checks()
        self.assertEqual(code, 1)
        self.assertIn("s1 2025-03", out)
        self.write(rows, reconcile=[], benchmark=dict(spec()["benchmark"], approved_exceptions={"s1 2025-03": "promotion confirmed with the store"}))
        code, out = self.checks()
        self.assertEqual(code, 0, out)
        self.assertIn("promotion confirmed", out)

    def test_quality_grade_blocks_until_approved(self):
        rows = [list(r) for r in ROWS]
        rows[3][3] = "E"
        self.write(rows, reconcile=[])
        code, out = self.checks()
        self.assertEqual(code, 1)
        label = f"{rows[3][0]} {rows[3][1]}"
        self.write(rows, reconcile=[], quality=dict(spec()["quality"], approved_exceptions={label: "graded E, stated in the record"}))
        code, out = self.checks()
        self.assertEqual(code, 0, out)

    def test_second_pass_must_agree(self):
        self.write(second_pass={"file": "second_pass.json", "key": "headline", "tolerance_pct": 0.5})
        code, out = self.checks()
        self.assertIn("not run", out)
        (self.req / "second_pass.json").write_text(json.dumps({"headline": 1}))
        code, out = self.checks()
        self.assertEqual(code, 1)
        self.assertIn("independent second pass agrees | **FAIL**", out)


class GateTests(Base):
    def test_gate_requires_checks_record_and_no_placeholders(self):
        self.write()
        code, out = self.gate()
        self.assertEqual(code, 1)
        self.assertIn("no CHECKS.md", out)
        self.checks()
        code, out = self.gate()
        self.assertIn("no RECORD.md", out)
        subprocess.run([sys.executable, str(HERE / "record.py"), str(self.req)], check=True, capture_output=True)
        code, out = self.gate()
        self.assertIn("placeholders", out)
        text = (self.req / "RECORD.md").read_text().replace("- <claim>", "- [Confirmed] totals as in the table").replace(
            "- <assumption>", "- calendar months").replace("<command that re-runs the pull and the checks>", "python3 pull.py")
        (self.req / "RECORD.md").write_text(text)
        code, out = self.gate()
        self.assertEqual(code, 0, out)

    def test_gate_catches_a_result_changed_after_its_checks(self):
        self.write()
        self.checks()
        subprocess.run([sys.executable, str(HERE / "record.py"), str(self.req)], check=True, capture_output=True)
        with open(self.req / "result.csv", "a") as f:
            f.write("s3,2025-01,1,A\n")
        code, out = self.gate()
        self.assertEqual(code, 1)
        self.assertIn("different result.csv", out)

    def test_gate_blocks_failed_checks(self):
        self.write(ROWS + [ROWS[1]], row_count={"min": 0, "max": 99})
        self.checks()
        code, out = self.gate()
        self.assertIn("checks failed", out)

    def test_record_copies_numbers_from_files(self):
        self.write()
        self.checks()
        subprocess.run([sys.executable, str(HERE / "record.py"), str(self.req)], check=True, capture_output=True)
        rec = (self.req / "RECORD.md").read_text()
        self.assertIn(f"{TOTAL_2025 + sum(98 + m for m in range(1, 13)) * 2:,.2f}", rec)
        self.assertIn("| s1 | 2025-01 | 101 | A |", rec)


if __name__ == "__main__":
    unittest.main(verbosity=1)
