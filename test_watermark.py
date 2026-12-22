# @Author: Ibrahim Bashir
# @Date: 22 December 2026
# @Version: 1.0.0
# Checks that the maths gives the numbers we expect. Run: python -m unittest

import unittest

import watermark


class WatermarkTests(unittest.TestCase):
    # The rule needs 11 hits counted once, but only 8 when counted five times.
    def test_hits_needed(self):
        self.assertFalse(watermark.judge(10)["Counted once, z above 3"])
        self.assertTrue(watermark.judge(11)["Counted once, z above 3"])
        self.assertFalse(watermark.judge(7)["Counted five times, z above 3"])
        self.assertTrue(watermark.judge(8)["Counted five times, z above 3"])
        self.assertFalse(watermark.judge(11)["Counted once, exact test"])
        self.assertTrue(watermark.judge(12)["Counted once, exact test"])

    # The calculated rates should match the numbers quoted in the README.
    def test_calculated_rates(self):
        rates = watermark.calculate(0.25)
        self.assertAlmostEqual(rates["Counted once, z above 3"], 0.0039, places=4)
        self.assertAlmostEqual(rates["Counted five times, z above 3"], 0.1018, places=4)
        self.assertAlmostEqual(rates["Counted once, exact test"], 0.0009, places=4)

    # Random trials should land close to the calculation.
    def test_experiment_agrees_with_calculation(self):
        expected = watermark.calculate(0.25)
        for rule, rate in watermark.simulate(0.25, 50_000).items():
            self.assertAlmostEqual(rate, expected[rule], delta=0.005)

    # A very repetitive text has few different pairs.
    def test_repeated_text(self):
        result = watermark.check_text("print ( x ) " * 20, keys=50)
        self.assertEqual(result["different_pairs"], 4)
        self.assertGreater(result["repetition"], 0.9)

    # A tiny text gets a clear refusal instead of a meaningless rate.
    def test_short_text_is_refused(self):
        with self.assertRaises(ValueError):
            watermark.check_text("too short")

    # Big counts must not crash the maths.
    def test_large_counts_do_not_overflow(self):
        self.assertAlmostEqual(watermark.chance_of_at_least(0, 5000, 0.25), 1.0, places=6)


if __name__ == "__main__":
    unittest.main()
