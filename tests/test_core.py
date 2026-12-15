import json
import tempfile
import unittest
from pathlib import Path

from api_bill.cli import main
from api_bill.core import (cheapest, estimate, estimate_all, format_usd,
                           load_prices, monthly_estimate)


class TestEstimate(unittest.TestCase):
    def test_offpeak_deepseek_flash(self):
        # 1M in @ $0.15 + 1M out @ $0.60 = $0.75
        r = estimate("deepseek-flash", 1_000_000, 1_000_000)
        self.assertAlmostEqual(r["input_cost_usd"], 0.15)
        self.assertAlmostEqual(r["output_cost_usd"], 0.60)
        self.assertAlmostEqual(r["total_cost_usd"], 0.75)

    def test_peak_prices_double_for_deepseek(self):
        off = estimate("deepseek-v4-pro", 1_000_000, 1_000_000)
        peak = estimate("deepseek-v4-pro", 1_000_000, 1_000_000, peak=True)
        self.assertAlmostEqual(off["total_cost_usd"], 0.66 + 1.98)
        self.assertAlmostEqual(peak["total_cost_usd"], 1.32 + 3.96)
        self.assertAlmostEqual(peak["total_cost_usd"], off["total_cost_usd"] * 2)

    def test_monthly_estimate_30_days(self):
        # 100/day * (2000 in, 1000 out) = 200k in + 100k out per day
        r = monthly_estimate("deepseek-flash", 100, 2_000, 1_000)
        self.assertEqual(r["daily_input_tokens"], 200_000)
        self.assertEqual(r["monthly_output_tokens"], 3_000_000)
        self.assertAlmostEqual(r["daily_cost_usd"], 0.2 * 0.15 + 0.1 * 0.60)
        self.assertAlmostEqual(r["monthly_cost_usd"], r["daily_cost_usd"] * 30)

    def test_custom_prices_merge_and_override(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "prices.json"
            path.write_text(json.dumps({
                "my-model": {"input": 0.5, "output": 1.5},
                "deepseek-flash": {"input": 0.20, "output": 0.80,
                                   "peak_input": 0.40, "peak_output": 1.60},
            }), encoding="utf-8")
            prices = load_prices(path)
        self.assertIn("deepseek-v4-pro", prices)  # built-ins kept
        self.assertAlmostEqual(
            estimate("my-model", 1_000_000, 0, prices=prices)["total_cost_usd"], 0.5)
        # peak defaults to off-peak when omitted
        self.assertAlmostEqual(
            estimate("my-model", 1_000_000, 0, peak=True,
                     prices=prices)["total_cost_usd"], 0.5)
        self.assertAlmostEqual(
            estimate("deepseek-flash", 1_000_000, 0, peak=True,
                     prices=prices)["total_cost_usd"], 0.40)

    def test_cheapest_selection_and_sorting(self):
        results = estimate_all(100_000, 50_000)
        self.assertEqual([r["total_cost_usd"] for r in results],
                         sorted(r["total_cost_usd"] for r in results))
        # example-cheap (0.10/0.40) beats deepseek-flash (0.15/0.60) here
        self.assertEqual(cheapest(results)["model"], "example-cheap")
        self.assertIsNone(cheapest([]))

    def test_unknown_model_and_negative_tokens_raise(self):
        with self.assertRaises(ValueError):
            estimate("no-such-model", 1, 1)
        with self.assertRaises(ValueError):
            estimate("deepseek-flash", -1, 0)

    def test_format_usd(self):
        self.assertEqual(format_usd(0.045), "$0.0450")
        self.assertEqual(format_usd(1234.5), "$1,234.50")

    def test_cli_demo_and_single_model(self):
        self.assertEqual(main(["--demo", "--lang", "zh"]), 0)
        self.assertEqual(main(["--input-tokens", "1000", "--output-tokens",
                               "500", "--model", "deepseek-flash",
                               "--format", "json"]), 0)
        self.assertEqual(main([]), 2)


if __name__ == "__main__":
    unittest.main()
