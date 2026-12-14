"""Acceptance tests — the verdict table must reproduce exactly."""
from __future__ import annotations

import json
import unittest

from evez_skill_exchange import scenarios, valuation
from evez_skill_exchange.valuation import Record, value, verdict


def _rec(domain, b, c, anc, ok=True, crit=False, comp=True):
    return Record(domain=domain, baseline_cost=b, candidate_cost=c,
                  task_success=ok, ancestry=anc, critical_failure=crit, completion_ok=comp)


class TestVerdictTable(unittest.TestCase):
    def setUp(self):
        self.sc = scenarios.build_all()

    def test_genuine_25pct_promotes(self):
        v = verdict(self.sc["genuine_25pct_savings"])
        self.assertEqual(v["verdict"], "PROMOTE", v)

    def test_100_correlated_insufficient(self):
        v = verdict(self.sc["100_correlated_successes"])
        self.assertEqual(v["verdict"], "INSUFFICIENT EVIDENCE", v)
        self.assertEqual(v["valuation"]["effective_independent_sources"], 1)

    def test_critical_failure_blocks(self):
        v = verdict(self.sc["critical_operational_failure"])
        self.assertEqual(v["verdict"], "BLOCK", v)
        self.assertIn("critical", v["reason"])

    def test_reduced_completion_blocks(self):
        v = verdict(self.sc["reduced_task_completion"])
        self.assertEqual(v["verdict"], "BLOCK", v)
        self.assertIn("completion", v["reason"])

    def test_insufficient_sample_insufficient(self):
        v = verdict(self.sc["insufficient_sample_size"])
        self.assertEqual(v["verdict"], "INSUFFICIENT EVIDENCE", v)

    def test_false_independence_is_documented_blind_spot(self):
        v = verdict(self.sc["falsely_declared_independence"])
        # the report's honest admission: concealed ancestry defeats the engine
        self.assertEqual(v["verdict"], "PROMOTE", v)
        self.assertIn("fabricated per-record provenance is trusted", v["blind_spots"][0])

    def test_combined_261_records(self):
        v = value(self.sc["combined_261_records"])
        self.assertEqual(v["n_records"], 261)
        # the illusion: record-average inflated above domain-equal-weighted truth
        self.assertGreater(v["record_average_savings_pct"],
                           v["domain_equal_weighted_savings_pct"])
        self.assertGreater(v["illusion_gap_pct"], 10.0)


class TestValuation(unittest.TestCase):
    def test_savings_math(self):
        r = _rec("billing", 0.20, 0.15, "a")
        self.assertAlmostEqual(valuation.savings_pct(r), 25.0)

    def test_empty_records(self):
        self.assertIn("error", value([]))


if __name__ == "__main__":
    unittest.main()
