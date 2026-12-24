import contextlib
import io
import json
import os
import unittest

from t3d3 import tableflow, cli

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOTEL = os.path.join(ROOT, "data", "hotel_slice.csv")


def base_booking(**over):
    b = {"reservation_ref": "SYN-1", "arrival_month": "July", "market_segment": "Online TA", "deposit_type": "No Deposit", "customer_type": "Transient", "lead_time": 200, "total_of_special_requests": 0}
    b.update(over)
    return b


class TableFlowTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.model = tableflow.TableFlowModel.from_csv(HOTEL)

    def test_trains_on_real_slice(self):
        self.assertEqual(self.model.n_rows, 30)
        self.assertGreater(self.model.cancelled_rows, 0)

    def test_soft_demand_above_firm_demand(self):
        soft = self.model.predict(base_booking())
        firm = self.model.predict(base_booking(market_segment="Direct", lead_time=5, total_of_special_requests=2))
        self.assertGreater(soft["cancellation_risk"], firm["cancellation_risk"])
        self.assertEqual(soft["demand_band"], "SOFT_DEMAND")
        self.assertEqual(soft["action"], "PREPARE_REDUCED_COVERS")
        self.assertEqual(firm["demand_band"], "FIRM_DEMAND")
        self.assertEqual(firm["action"], "CONFIRM_EXTRA_STAFF_AND_PREP")

    def test_demand_confidence_is_complement(self):
        out = self.model.predict(base_booking())
        self.assertAlmostEqual(out["demand_confidence"], round(1 - out["cancellation_risk"], 4))
        self.assertEqual(out["currency"], "EUR")

    def test_invalid_input_is_rejected(self):
        with self.assertRaises(ValueError):
            self.model.predict(base_booking(arrival_month="Smarch"))
        with self.assertRaises(ValueError):
            self.model.predict(base_booking(deposit_type="Crypto"))
        with self.assertRaises(ValueError):
            self.model.predict(base_booking(lead_time=-5))
        with self.assertRaises(ValueError):
            self.model.predict(base_booking(reservation_ref=""))
        with self.assertRaises(ValueError):
            self.model.predict({"reservation_ref": "X"})

    def test_cli_returns_json(self):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = cli.main(["tableflow", "--data", HOTEL, "--booking", json.dumps(base_booking())])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(buf.getvalue())["model"], "TABLEFLOW")


if __name__ == "__main__":
    unittest.main()
