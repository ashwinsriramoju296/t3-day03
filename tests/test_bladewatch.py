import contextlib
import csv
import io
import json
import os
import unittest

from t3d3 import bladewatch, cli

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CMAPSS = os.path.join(ROOT, "data", "cmapss_slice.csv")


def row_to_record(row):
    rec = {"unit": int(row["unit"]), "cycle": int(row["cycle"])}
    for s in bladewatch.SENSORS:
        rec[s] = float(row[s])
    return rec


class BladeWatchTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.model = bladewatch.BladeWatchModel.from_csv(CMAPSS)
        with open(CMAPSS, newline="", encoding="utf-8") as handle:
            cls.rows = list(csv.DictReader(handle))

    def test_trains_on_real_slice(self):
        self.assertEqual(self.model.n_rows, 30)
        self.assertEqual(len(self.model.medians), 7)
        for sensor in bladewatch.SENSORS:
            self.assertGreaterEqual(self.model.mads[sensor], 0)

    def test_early_life_and_late_life_bands(self):
        early_rec = {"unit": 1, "cycle": 1, **{s: round(self.model.medians[s], 3) for s in bladewatch.SENSORS}}
        early = self.model.predict(early_rec)
        last = self.model.predict(dict(early_rec, s2=665.0, s3=1650.0, s4=1520.0, s7=600.0, s11=57.0, s12=580.0, s15=9.0))
        self.assertEqual(early["band"], "NORMAL")
        self.assertEqual(early["action"], "ROUTINE_OPERATION")
        self.assertGreater(last["health_score"], early["health_score"])
        self.assertIn(last["band"], {"MONITOR", "SHOP"})
        self.assertNotEqual(last["action"], "ROUTINE_OPERATION")

    def test_output_has_no_rul_claim(self):
        out = self.model.predict(row_to_record(self.rows[0]))
        self.assertIn("not a remaining-useful-life claim", out["note"])
        self.assertIn("C-MAPSS", out["dataset"])
        self.assertLessEqual(len(out["top_deviating_sensors"]), 3)

    def test_invalid_input_is_rejected(self):
        good = row_to_record(self.rows[0])
        with self.assertRaises(ValueError):
            self.model.predict(dict(good, cycle=0))
        with self.assertRaises(ValueError):
            self.model.predict(dict(good, s2=50.0))
        with self.assertRaises(ValueError):
            self.model.predict(dict(good, s3="hot"))
        missing = dict(good)
        missing.pop("s7")
        with self.assertRaises(ValueError):
            self.model.predict(missing)

    def test_cli_returns_json(self):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = cli.main(["bladewatch", "--data", CMAPSS, "--record", json.dumps(row_to_record(self.rows[0]))])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(buf.getvalue())["model"], "BLADEWATCH")


if __name__ == "__main__":
    unittest.main()
