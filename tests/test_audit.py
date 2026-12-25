import json
import tempfile
import unittest
from pathlib import Path

from freight_invoice_audit.audit import audit_csv
from freight_invoice_audit.cli import main


SAMPLE = """shipment_id,carrier,quoted_cost,invoiced_cost,weight_lb,miles,accessorial_cost
S-1,North Line,1000,1125,500,300,125
S-2,North Line,800,810,400,250,0
S-1,South Freight,600,600,,200,
S-3,South Freight,500,475,250,,25
"""


class AuditTests(unittest.TestCase):
    def write_csv(self, text):
        handle = tempfile.NamedTemporaryFile(
            mode="w", suffix=".csv", delete=False, encoding="utf-8"
        )
        handle.write(text)
        handle.close()
        self.addCleanup(lambda: Path(handle.name).unlink(missing_ok=True))
        return handle.name

    def test_flags_over_tolerance(self):
        result = audit_csv(self.write_csv(SAMPLE), tolerance_percent=2)
        self.assertTrue(any("beyond" in flag for flag in result.shipments[0].flags))
        self.assertFalse(any("beyond" in flag for flag in result.shipments[1].flags))

    def test_duplicate_and_missing_fields(self):
        result = audit_csv(self.write_csv(SAMPLE))
        self.assertIn("Duplicate shipment_id", result.shipments[0].flags)
        self.assertIn("Missing weight_lb", result.shipments[2].flags)
        self.assertIn("Missing miles", result.shipments[3].flags)

    def test_carrier_summary(self):
        result = audit_csv(self.write_csv(SAMPLE))
        north = [item for item in result.carriers if item.carrier == "North Line"][0]
        self.assertEqual(north.shipments, 2)
        self.assertEqual(north.total_quoted, 1800)
        self.assertEqual(north.total_invoiced, 1935)
        self.assertEqual(north.overcharge_amount, 135)
        self.assertAlmostEqual(north.overcharge_rate_percent, 7.5)

    def test_json_and_markdown_reports(self):
        result = audit_csv(self.write_csv(SAMPLE))
        data = json.loads(result.to_json())
        self.assertEqual(data["shipments"][0]["shipment_id"], "S-1")
        markdown = result.to_markdown()
        self.assertIn("Carrier summary", markdown)
        self.assertIn("North Line", markdown)

    def test_missing_column_raises(self):
        path = self.write_csv("shipment_id,carrier\nS-1,North Line\n")
        with self.assertRaises(ValueError):
            audit_csv(path)

    def test_negative_tolerance_raises(self):
        with self.assertRaises(ValueError):
            audit_csv(self.write_csv(SAMPLE), tolerance_percent=-1)

    def test_cli_writes_json_file(self):
        csv_path = self.write_csv(SAMPLE)
        with tempfile.TemporaryDirectory() as folder:
            output = Path(folder) / "report.json"
            code = main(
                [
                    "audit",
                    csv_path,
                    "--tolerance-percent",
                    "5",
                    "--format",
                    "json",
                    "--output",
                    str(output),
                ]
            )
            self.assertEqual(code, 0)
            data = json.loads(output.read_text(encoding="utf-8"))
            self.assertEqual(data["tolerance_percent"], 5)


if __name__ == "__main__":
    unittest.main()
