import unittest

from freight_invoice_audit.metrics import (
    accessorial_share,
    cost_per_mile,
    cost_per_pound,
    variance_amount,
    variance_percent,
)


class MetricsTests(unittest.TestCase):
    def test_variance_amount(self):
        self.assertEqual(variance_amount(1000, 1125), 125)

    def test_variance_percent(self):
        self.assertAlmostEqual(variance_percent(1000, 1125), 12.5)

    def test_variance_percent_zero_quote(self):
        self.assertIsNone(variance_percent(0, 100))

    def test_cost_per_mile(self):
        self.assertAlmostEqual(cost_per_mile(900, 300), 3.0)

    def test_cost_per_mile_missing(self):
        self.assertIsNone(cost_per_mile(900, None))
        self.assertIsNone(cost_per_mile(900, 0))

    def test_cost_per_pound(self):
        self.assertAlmostEqual(cost_per_pound(900, 450), 2.0)

    def test_accessorial_share(self):
        self.assertAlmostEqual(accessorial_share(1000, 150), 15.0)

    def test_accessorial_share_missing(self):
        self.assertIsNone(accessorial_share(1000, None))


if __name__ == "__main__":
    unittest.main()
