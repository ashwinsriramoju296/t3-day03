# Data manifest: t3-day03

All files in this folder are real data from the named public datasets. No simulated rows.

| File | Source dataset | Real rows | Rows in full file | How it was made |
|---|---|---|---|---|
| `telco_slice.csv` | Kaggle Telco Customer Churn (IBM sample), 7,043 rows, 21 columns | 30 | 7,043 | First 30 data rows from the public zip `https://www.kaggle.com/api/v1/datasets/download/blastchar/telco-customer-churn`, read 2026-12-24 |
| `hotel_slice.csv` | Kaggle Hotel Booking Demand, Antonio, Almeida, Nunes, Data in Brief 2019, 119,390 rows, 32 columns | 30 | 119,390 | First 30 data rows from the public zip `https://www.kaggle.com/api/v1/datasets/download/jessemostipak/hotel-booking-demand`, read 2026-12-24. All 30 rows are Resort Hotel. |
| `cmapss_slice.csv` | NASA C-MAPSS Turbofan Engine Degradation Simulation Data Set, NASA Ames PCoE, Saxena & Goebel 2008 | 30 | 20,631 rows (train_FD001.txt), 100 engines | First 30 rows of train_FD001.txt from the public mirror `https://raw.githubusercontent.com/hankroark/Turbofan-Engine-Degradation/master/CMAPSSData/train_FD001.txt`, read 2026-12-24. Columns kept: unit, cycle, s2, s3, s4, s7, s11, s12, s14, s15. |

## Notes
- C-MAPSS is NASA simulation data, not a real fleet. BLADEWATCH reports a condition index from sensor deviation only; it makes no remaining-useful-life claim.
- Full-file checks run during build: Telco 7,043 rows, 1,869 churned (26.5%); Hotel 119,390 rows, 44,224 cancelled (37.0%); C-MAPSS train_FD001 20,631 rows, 100 engines, max cycle 362.
- Rebuild with `python3 scripts/fetch_datasets.py --out data/full`.
