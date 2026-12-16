"""Properties the EaR model must satisfy, whatever the random storms."""
import unittest

from beacon.models.ear import EaRParams, simulate, tail_stats


class EaRModelTests(unittest.TestCase):
    def setUp(self):
        self.params = EaRParams.from_mapping({"samples": 300, "zones": 24})
        self.result = simulate(self.params)
        self.by_key = {s["key"]: s for s in self.result["strategies"]}

    def test_every_strategy_reports_every_hour(self):
        for strategy in self.result["strategies"]:
            self.assertEqual(len(strategy["ear"]), self.params.horizon)
            self.assertEqual(len(strategy["cvar"]), self.params.horizon)

    def test_losses_are_shares(self):
        for strategy in self.result["strategies"]:
            for value in strategy["ear"] + strategy["cvar"] + strategy["mean"]:
                self.assertGreaterEqual(value, 0.0)
                self.assertLessEqual(value, 1.0)

    def test_cvar_is_never_below_var(self):
        for strategy in self.result["strategies"]:
            for var, cvar in zip(strategy["ear"], strategy["cvar"]):
                self.assertGreaterEqual(cvar + 1e-9, var)

    def test_more_backup_never_increases_risk(self):
        base, uniform = self.by_key["baseline"], self.by_key["uniform"]
        for b, u in zip(base["mean"], uniform["mean"]):
            self.assertLessEqual(u, b + 1e-9)

    def test_outage_mode_control_never_hurts(self):
        coordinated, beacon = self.by_key["coordinated"], self.by_key["beacon"]
        for c, b in zip(coordinated["mean"], beacon["mean"]):
            self.assertLessEqual(b, c + 1e-9)

    def test_roaming_never_increases_loss(self):
        no_roaming = simulate(EaRParams.from_mapping({"samples": 300, "zones": 24, "roaming": False}))
        base_roaming = self.by_key["baseline"]["mean"]
        base_no = {s["key"]: s for s in no_roaming["strategies"]}["baseline"]["mean"]
        for with_roaming, without in zip(base_roaming, base_no):
            self.assertLessEqual(with_roaming, without + 1e-9)

    def test_input_is_clamped(self):
        params = EaRParams.from_mapping({"severity": 7, "alpha": -1, "samples": "lots", "target_hours": 99})
        self.assertEqual(params.severity, 1.0)
        self.assertEqual(params.alpha, 0.01)
        self.assertEqual(params.samples, EaRParams().samples)
        self.assertLessEqual(params.target_hours, params.horizon)

    def test_tail_stats(self):
        mean, var, cvar = tail_stats([0.0] * 95 + [1.0] * 5, 0.05)
        self.assertAlmostEqual(mean, 0.05)
        self.assertEqual(var, 0.0)     # 95% of storms lose nobody
        self.assertEqual(cvar, 1.0)    # the worst 5% lose everyone
        _, var2, cvar2 = tail_stats([0.0] * 90 + [0.5] * 10, 0.05)
        self.assertEqual(var2, 0.5)
        self.assertEqual(cvar2, 0.5)


if __name__ == "__main__":
    unittest.main()
