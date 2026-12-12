from unittest import TestCase
from pathlib import Path
from tempfile import TemporaryDirectory
from reconcile import ROOT, reconcile


class Tests(TestCase):
    def test_statuses(self):
        results = reconcile(ROOT / "source.csv", ROOT / "target.csv")
        self.assertEqual(
            [r["status"] for r in results],
            [
                "matched",
                "amount_mismatch",
                "currency_mismatch",
                "missing",
                "matched",
                "extra",
            ],
        )
        self.assertEqual(results[1]["source_cents"] - results[1]["target_cents"], 9)
        self.assertEqual(results[0]["order_id"], "000001")

    def test_identity(self):
        self.assertTrue(
            all(
                r["status"] == "matched"
                for r in reconcile(ROOT / "source.csv", ROOT / "source.csv")
            )
        )

    def test_invalid_inputs(self):
        with TemporaryDirectory() as d:
            path = Path(d) / "bad.csv"
            for row in [
                "000001,0010,USD,1",
                "000009,0010,USD,0.001",
                "000009,0010,EUR,NaN",
            ]:
                path.write_text((ROOT / "source.csv").read_text() + row)
                with self.assertRaises(ValueError):
                    reconcile(path, ROOT / "target.csv")
