# t3-day03: Track 3, Day 3 (2026-12-22) (AI-First Product Manager)

Day 3 catch-up. Three product proofs for three industries and three countries: 5G / Open RAN (Bahrain), Aircraft MRO (EU), Restaurants (Monaco). No industry+country combination repeats an earlier piece.

| Piece | Product | Industry | Country | Dataset | Prototype |
|---|---|---|---|---|---|
| 4 | RANRETAIN | 5G / Open RAN | Bahrain | Kaggle Telco Customer Churn (IBM sample), 7,043 rows, 21 columns | `t3d3/ranretain.py` |
| 5 | BLADEWATCH | Aircraft MRO | EU | NASA C-MAPSS Turbofan Engine Degradation Simulation Data Set, NASA Ames PCoE, Saxena & Goebel 2008 | `t3d3/bladewatch.py` |
| 6 | TABLEFLOW | Restaurants | Monaco | Kaggle Hotel Booking Demand, Antonio, Almeida, Nunes, Data in Brief 2019, 119,390 rows, 32 columns | `t3d3/tableflow.py` |

PRDs with Problem, Buyer, Dataset, AI feature, Prototype, Pricing, GTM, Key insight, Decision, Risk killed, Status: `day03/piece4_ranretain_prd.md`, `day03/piece5_bladewatch_prd.md`, `day03/piece6_tableflow_prd.md`.

## What is real and what is not
- All files in `data/` are real rows from the named public datasets (see `data/MANIFEST.md`). No simulated rows are committed.
- C-MAPSS is NASA simulation data from train_FD001.txt. BLADEWATCH reports a sensor-deviation condition band, not a remaining-useful-life prediction. Tests use a degraded sensor record to exercise the upper bands.
- RANRETAIN and TABLEFLOW models are smoothed naive-Bayes scorecards. Their probabilities are ranking signals, not calibrated production probabilities.
- All prices are proposed list prices for these product proofs, not observed market prices.
- No client names, no client data, no invented links.

## Layout
```
t3d3/__init__.py
t3d3/ranretain.py     RANRETAIN (Bahrain 5G / Open RAN, real Telco slice)
t3d3/bladewatch.py    BLADEWATCH (EU Aircraft MRO, real C-MAPSS slice, not an RUL claim)
t3d3/tableflow.py     TABLEFLOW (Monaco Restaurants, real Hotel Booking Demand slice)
t3d3/cli.py           CLI: ranretain, bladewatch, tableflow
tests/                unittest suite (16 tests)
data/                 real dataset slices + MANIFEST.md
scripts/fetch_datasets.py  rebuild slices from public sources
day03/                one PRD per piece
```

## Run
```
cd t3-day03
python3 -m unittest discover -s tests -t . -v
python3 -m t3d3.cli ranretain --data data/telco_slice.csv --customer '{"Contract":"Month-to-month","InternetService":"Fiber optic","PaymentMethod":"Electronic check","TechSupport":"No","OnlineSecurity":"No","PaperlessBilling":"Yes","tenure":2}'
python3 -m t3d3.cli bladewatch --data data/cmapss_slice.csv --record '{"unit":1,"cycle":1,"s2":641.82,"s3":1589.70,"s4":1400.60,"s7":554.36,"s11":47.47,"s12":521.66,"s15":8.4195}'
python3 -m t3d3.cli tableflow --data data/hotel_slice.csv --booking '{"reservation_ref":"SYN-1","arrival_month":"July","market_segment":"Online TA","deposit_type":"No Deposit","customer_type":"Transient","lead_time":200,"total_of_special_requests":0}'
```
Python 3.12, standard library only. No install step.

## Test result (real output, run 2026-12-24)
```
$ python3 -m unittest discover -s tests -t . 
Ran 16 tests in 0.016s

OK
```

## Full-data checks run during build (not committed)
- Telco Customer Churn: 7,043 rows, 1,869 churned, base rate 26.5%. Month-to-month 42.7% churn, Two year 2.8%. Fiber optic 41.9%, DSL 19.0%.
- Hotel Booking Demand: 119,390 rows, 44,224 cancelled, 37.0% cancel. Resort Hotel 40,060 rows, 27.8% cancel. City Hotel 79,330 rows, 41.7% cancel. Non Refund rows cancel 14,494 of 14,587 (99.4%, source-file quirk).
- NASA C-MAPSS train_FD001: 20,631 rows, 100 engines, 26 columns, cycle length 128 to 362. Repo slice: 30 rows, engine 1 cycles 1-30, columns unit, cycle, s2, s3, s4, s7, s11, s12, s14, s15.

## BLOCKED-TOOL
- None for t3-day03. All allowed datasets were fetched from public sources and the tests ran.
