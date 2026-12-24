"""Rebuild the committed real slices from public dataset sources.

Usage: python3 scripts/fetch_datasets.py --out data/full
Sources: Kaggle Telco Customer Churn (blastchar), Kaggle Hotel Booking Demand
(jessemostipak), NASA C-MAPSS train_FD001.txt (public mirror). See data/MANIFEST.md.
"""
from __future__ import annotations

import argparse, csv, io, os, urllib.request, zipfile

TELCO = "https://www.kaggle.com/api/v1/datasets/download/blastchar/telco-customer-churn"
HOTEL = "https://www.kaggle.com/api/v1/datasets/download/jessemostipak/hotel-booking-demand"
CMAPSS = "https://raw.githubusercontent.com/hankroark/Turbofan-Engine-Degradation/master/CMAPSSData/train_FD001.txt"
UA = {"User-Agent": "curl/8"}


def _get(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=180) as resp:
        return resp.read()


def fetch_table_zip(url, inner, out_csv, limit=30):
    with zipfile.ZipFile(io.BytesIO(_get(url))) as zf:
        rows = list(csv.DictReader(io.StringIO(zf.read(inner).decode("utf-8-sig"))))
    with open(out_csv, "w", newline="", encoding="utf-8") as h:
        w = csv.DictWriter(h, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows[:limit])
    return len(rows)


def fetch_cmapss(out_csv, limit=30):
    lines = [ln.split() for ln in _get(CMAPSS).decode("utf-8").splitlines() if ln.strip()]
    idx = [0, 1, 6, 7, 8, 11, 15, 16, 18, 19]
    cols = ["unit", "cycle", "s2", "s3", "s4", "s7", "s11", "s12", "s14", "s15"]
    with open(out_csv, "w", newline="", encoding="utf-8") as h:
        w = csv.DictWriter(h, fieldnames=cols); w.writeheader()
        for row in lines[:limit]:
            w.writerow({c: row[i] for c, i in zip(cols, idx)})
    return len(lines)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="data")
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    print("telco full rows:", fetch_table_zip(TELCO, "WA_Fn-UseC_-Telco-Customer-Churn.csv", os.path.join(args.out, "telco_slice.csv")))
    print("hotel full rows:", fetch_table_zip(HOTEL, "hotel_bookings.csv", os.path.join(args.out, "hotel_slice.csv")))
    print("cmapss full rows:", fetch_cmapss(os.path.join(args.out, "cmapss_slice.csv")))


if __name__ == "__main__":
    main()
