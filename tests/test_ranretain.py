import contextlib
import io
import json
import os
import unittest

from t3d3 import ranretain, cli

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TELCO = os.path.join(ROOT, "data", "telco_slice.csv")


def base_customer(**over):
    c = {"Contract": "Month-to-month", "InternetService": "Fiber optic", "PaymentMethod": "Electronic check", "TechSupport": "No", "OnlineSecurity": "No", "PaperlessBilling": "Yes", "tenure": 2}
    c.update(over)
    return c


class RanRetainTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.model = ranretain.RanRetainModel.from_csv(TELCO)

    def test_trains_on_real_slice(self):
        self.assertEqual(self.model.n_rows, 30)
        self.assertGreater(self.model.churn_rows, 0)

    def test_high_risk_gets_save_action(self):
        hot = self.model.predict(base_customer())
        self.assertEqual(hot["band"], "HIGH")
        self.assertEqual(hot["program"], "RETAIN")
        self.assertEqual(hot["action"], "SAVE_CALL_WITH_5G_CONTRACT_OFFER")
        self.assertEqual(hot["currency"], "BHD")

    def test_low_risk_dsl_gets_5g_upsell(self):
        calm_dsl = self.model.predict(base_customer(Contract="Two year", InternetService="DSL", PaymentMethod="Credit card (automatic)", TechSupport="Yes", OnlineSecurity="Yes", PaperlessBilling="No", tenure=60))
        self.assertEqual(calm_dsl["band"], "LOW")
        self.assertEqual(calm_dsl["program"], "UPSELL")
        self.assertEqual(calm_dsl["action"], "UPSELL_5G_HOME_AND_FIBER")

    def test_low_risk_fiber_is_hold(self):
        calm_fiber = self.model.predict(base_customer(Contract="Two year", InternetService="Fiber optic", PaymentMethod="Credit card (automatic)", TechSupport="Yes", OnlineSecurity="Yes", PaperlessBilling="No", tenure=60))
        self.assertEqual(calm_fiber["program"], "HOLD")
        self.assertEqual(calm_fiber["action"], "NO_OUTREACH")

    def test_invalid_input_is_rejected(self):
        with self.assertRaises(ValueError):
            self.model.predict(base_customer(Contract="Lifetime"))
        with self.assertRaises(ValueError):
            self.model.predict(base_customer(tenure=-1))
        with self.assertRaises(ValueError):
            self.model.predict({"Contract": "Two year"})
        with self.assertRaises(ValueError):
            self.model.predict(base_customer(tenure="many"))

    def test_cli_returns_json(self):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = cli.main(["ranretain", "--data", TELCO, "--customer", json.dumps(base_customer())])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(buf.getvalue())["model"], "RANRETAIN")


if __name__ == "__main__":
    unittest.main()
