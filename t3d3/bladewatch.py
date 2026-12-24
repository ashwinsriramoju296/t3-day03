"""BLADEWATCH prototype: engine health gate for an EU aircraft MRO shop.

Dataset: NASA C-MAPSS Turbofan Engine Degradation Simulation Data Set,
NASA Ames PCoE, Saxena & Goebel 2008 (train_FD001.txt mirror).
Method: deterministic sensor deviation from an early-life reference median/MAD.
The output is a condition band, not a remaining-useful-life prediction.
"""

from __future__ import annotations

import csv
import statistics
from dataclasses import dataclass, field

DATASET_NAME = "NASA C-MAPSS Turbofan Engine Degradation Simulation Data Set, NASA Ames PCoE, Saxena & Goebel 2008"
CURRENCY = "EUR"
SENSORS = ("s2", "s3", "s4", "s7", "s11", "s12", "s15")
SENSOR_RANGES = {"s2": (550.0, 750.0), "s3": (1300.0, 1750.0), "s4": (1100.0, 1600.0), "s7": (400.0, 700.0), "s11": (35.0, 60.0), "s12": (400.0, 650.0), "s15": (6.0, 12.0)}
MONITOR_BAND = 3.0
SHOP_BAND = 6.0


def validate_record(record: dict) -> dict:
    if not isinstance(record, dict):
        raise ValueError("record must be a JSON object")
    required = ["unit", "cycle"] + list(SENSORS)
    missing = [k for k in required if k not in record]
    if missing:
        raise ValueError("missing required field(s): " + ", ".join(sorted(missing)))
    clean = {}
    for name, low, high in (("unit", 1, 1000), ("cycle", 1, 1000)):
        value = record[name]
        if isinstance(value, bool) or not isinstance(value, int) or value < low or value > high:
            raise ValueError(f"{name} must be an integer between {low} and {high}")
        clean[name] = value
    for name, (low, high) in SENSOR_RANGES.items():
        value = record[name]
        if isinstance(value, bool) or not isinstance(value, (int, float)) or value != value:
            raise ValueError(f"{name} must be a number")
        if value < low or value > high:
            raise ValueError(f"{name} must be between {low} and {high}")
        clean[name] = float(value)
    return clean


@dataclass
class BladeWatchModel:
    n_rows: int = 0
    medians: dict = field(default_factory=dict)
    mads: dict = field(default_factory=dict)

    def train(self, rows: list[dict]) -> "BladeWatchModel":
        if not rows:
            raise ValueError("cannot train on zero rows")
        missing = [c for c in ["unit", "cycle"] + list(SENSORS) if c not in rows[0]]
        if missing:
            raise ValueError("dataset missing column(s): " + ", ".join(missing))
        values = {s: [float(r[s]) for r in rows] for s in SENSORS}
        self.medians = {s: statistics.median(values[s]) for s in SENSORS}
        self.mads = {s: statistics.median([abs(v - self.medians[s]) for v in values[s]]) for s in SENSORS}
        self.n_rows = len(rows)
        return self

    @classmethod
    def from_csv(cls, path: str, limit: int | None = None) -> "BladeWatchModel":
        with open(path, newline="", encoding="utf-8") as handle:
            rows = list(csv.DictReader(handle))
        if limit is not None:
            rows = rows[:limit]
        return cls().train(rows)

    def predict(self, record: dict) -> dict:
        if self.n_rows == 0:
            raise ValueError("model is not trained")
        clean = validate_record(record)
        deviations = []
        for sensor in SENSORS:
            scale = max(self.mads[sensor], 0.1)
            z = abs(clean[sensor] - self.medians[sensor]) / scale
            deviations.append({"sensor": sensor, "value": clean[sensor], "deviation_score": round(z, 3)})
        deviations.sort(key=lambda d: d["deviation_score"], reverse=True)
        health_score = round(sum(d["deviation_score"] for d in deviations[:2]) / 2, 3)
        if health_score >= SHOP_BAND:
            band, action = "SHOP", "SCHEDULE_ENGINE_SHOP_INSPECTION"
        elif health_score >= MONITOR_BAND:
            band, action = "MONITOR", "INSPECT_WITHIN_10_CYCLES"
        else:
            band, action = "NORMAL", "ROUTINE_OPERATION"
        return {"model": "BLADEWATCH", "currency": CURRENCY, "unit": clean["unit"], "cycle": clean["cycle"],
                "health_score": health_score, "band": band, "action": action,
                "top_deviating_sensors": deviations[:3], "dataset": DATASET_NAME, "rows_used": self.n_rows,
                "note": "Condition index from sensor deviation only; not a remaining-useful-life claim."}
