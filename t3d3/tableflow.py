"""TABLEFLOW prototype: covers-plan risk for a Monaco restaurant group.

Dataset: Kaggle Hotel Booking Demand, Antonio, Almeida, Nunes, Data in Brief 2019,
119,390 rows, 32 columns. Partner-hotel booking pace is used as a demand proxy.
Model: smoothed naive-Bayes additive log-odds scorecard. Ranking signal only.
"""

from __future__ import annotations

import csv
import math
from dataclasses import dataclass, field

DATASET_NAME = "Kaggle Hotel Booking Demand, Antonio, Almeida, Nunes, Data in Brief 2019, 119,390 rows, 32 columns"
CURRENCY = "EUR"
MONTHS = {"January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"}
CATEGORICAL_ALLOWED = {
    "market_segment": {"Online TA", "Offline TA/TO", "Groups", "Direct", "Corporate", "Complementary", "Aviation", "Undefined"},
    "deposit_type": {"No Deposit", "Non Refund", "Refundable"},
    "customer_type": {"Transient", "Transient-Party", "Contract", "Group"},
}
LEAD_BANDS = ((7, "0-7"), (30, "8-30"), (90, "31-90"), (180, "91-180"), (10**9, "181+"))
HIGH_BAND = 0.35
WATCH_BAND = 0.20


def lead_band(days: float) -> str:
    for upper, label in LEAD_BANDS:
        if days <= upper:
            return label
    return "181+"


def _logit(p: float) -> float:
    p = min(max(p, 1e-6), 1 - 1e-6)
    return math.log(p / (1 - p))


def _sigmoid(x: float) -> float:
    if x >= 0:
        z = math.exp(-x); return 1 / (1 + z)
    z = math.exp(x); return z / (1 + z)


def validate_booking(booking: dict) -> dict:
    if not isinstance(booking, dict):
        raise ValueError("booking must be a JSON object")
    required = list(CATEGORICAL_ALLOWED) + ["reservation_ref", "arrival_month", "lead_time", "total_of_special_requests"]
    missing = [k for k in required if k not in booking]
    if missing:
        raise ValueError("missing required field(s): " + ", ".join(sorted(missing)))
    ref = booking["reservation_ref"]
    if not isinstance(ref, str) or not ref.strip():
        raise ValueError("reservation_ref must be a non-empty string")
    clean = {"reservation_ref": ref.strip()}
    if booking["arrival_month"] not in MONTHS:
        raise ValueError(f"invalid arrival_month={booking['arrival_month']!r}")
    clean["arrival_month"] = booking["arrival_month"]
    for name, allowed in CATEGORICAL_ALLOWED.items():
        if booking[name] not in allowed:
            raise ValueError(f"invalid {name}={booking[name]!r}; allowed: {', '.join(sorted(allowed))}")
        clean[name] = booking[name]
    for name, low, high in (("lead_time", 0, 1000), ("total_of_special_requests", 0, 10)):
        value = booking[name]
        if isinstance(value, bool) or not isinstance(value, (int, float)) or value != value:
            raise ValueError(f"{name} must be a number")
        if value < low or value > high:
            raise ValueError(f"{name} must be between {low} and {high}")
        clean[name] = float(value)
    return clean


def _buckets(clean: dict) -> dict:
    out = {name: clean[name] for name in CATEGORICAL_ALLOWED}
    out["arrival_month"] = clean["arrival_month"]
    out["lead_band"] = lead_band(clean["lead_time"])
    out["special_requests_band"] = "0" if clean["total_of_special_requests"] == 0 else "1+"
    return out


@dataclass
class TableFlowModel:
    alpha: float = 1.0
    n_rows: int = 0
    cancelled_rows: int = 0
    base_rate: float = 0.0
    tables: dict = field(default_factory=dict)

    def train(self, rows: list[dict]) -> "TableFlowModel":
        if not rows:
            raise ValueError("cannot train on zero rows")
        required = list(CATEGORICAL_ALLOWED) + ["arrival_date_month", "lead_time", "total_of_special_requests", "is_canceled"]
        missing = [c for c in required if c not in rows[0]]
        if missing:
            raise ValueError("dataset missing column(s): " + ", ".join(missing))
        tables = {}
        cancelled = 0
        for row in rows:
            label = str(row["is_canceled"]).strip() == "1"
            cancelled += int(label)
            clean = {"arrival_month": row["arrival_date_month"], "market_segment": row["market_segment"], "deposit_type": row["deposit_type"], "customer_type": row["customer_type"], "lead_time": float(row["lead_time"]), "total_of_special_requests": float(row["total_of_special_requests"])}
            for name, bucket in _buckets(clean).items():
                cell = tables.setdefault(name, {}).setdefault(bucket, [0, 0]); cell[0] += 1; cell[1] += int(label)
        self.n_rows = len(rows); self.cancelled_rows = cancelled
        self.base_rate = (cancelled + self.alpha) / (len(rows) + 2 * self.alpha)
        self.tables = tables
        return self

    @classmethod
    def from_csv(cls, path: str, limit: int | None = None) -> "TableFlowModel":
        with open(path, newline="", encoding="utf-8") as handle:
            rows = list(csv.DictReader(handle))
        if limit is not None:
            rows = rows[:limit]
        return cls().train(rows)

    def predict(self, booking: dict) -> dict:
        if self.n_rows == 0:
            raise ValueError("model is not trained")
        clean = validate_booking(booking)
        base_logit = _logit(self.base_rate)
        score = base_logit
        drivers = []
        for name, bucket in _buckets(clean).items():
            cell = self.tables.get(name, {}).get(bucket)
            if cell is None:
                continue
            rate = (cell[1] + self.alpha) / (cell[0] + 2 * self.alpha)
            contribution = _logit(rate) - base_logit
            score += contribution
            drivers.append({"field": name, "bucket": bucket, "log_odds_contribution": round(contribution, 4)})
        probability = round(min(max(_sigmoid(score), 0.001), 0.999), 4)
        if probability >= HIGH_BAND:
            band, action = "SOFT_DEMAND", "PREPARE_REDUCED_COVERS"
        elif probability >= WATCH_BAND:
            band, action = "UNCERTAIN_DEMAND", "HOLD_PLAN_AND_REVIEW_72H"
        else:
            band, action = "FIRM_DEMAND", "CONFIRM_EXTRA_STAFF_AND_PREP"
        drivers.sort(key=lambda d: d["log_odds_contribution"], reverse=True)
        return {"model": "TABLEFLOW", "currency": CURRENCY, "reservation_ref": clean["reservation_ref"],
                "arrival_month": clean["arrival_month"], "cancellation_risk": probability,
                "demand_confidence": round(1 - probability, 4), "demand_band": band, "action": action,
                "top_drivers": drivers[:3], "dataset": DATASET_NAME, "rows_used": self.n_rows,
                "base_cancel_rate": round(self.cancelled_rows / self.n_rows, 4)}
