import tempfile
import unittest
from dataclasses import replace
from pathlib import Path
from andes_risk.core import evaluate, load_observations, make_synthetic_csv


class TemporalIntegrity(unittest.TestCase):
    def test_duplicate_csv_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = make_synthetic_csv(Path(tmp) / "demo.csv")
            lines = path.read_text().splitlines()
            path.write_text("\n".join(lines + [lines[1]]) + "\n")
            with self.assertRaisesRegex(ValueError, "Duplicate"):
                load_observations(path)

    def test_date_groups_not_split(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = make_synthetic_csv(Path(tmp) / "demo.csv", n=40)
            rows = load_observations(path)
            rows += [replace(row, site_id=row.site_id + "-two") for row in rows]
            report = evaluate(rows, 0.76)
            self.assertLess(report["train_end_date"], report["test_start_date"])
            self.assertEqual(report["train_count"] + report["test_count"], 80)
            self.assertAlmostEqual(report["actual_train_fraction"], report["train_count"] / 80)
            with self.assertRaisesRegex(ValueError, "Duplicate"):
                evaluate(rows + [rows[0]])
