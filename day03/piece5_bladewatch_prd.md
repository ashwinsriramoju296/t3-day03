# Piece 5 PRD: BLADEWATCH

- **Name:** BLADEWATCH
- **Track / Piece:** Track 3 (AI-First Product Manager), Day 3 (2026-12-22), Piece 5
- **Industry (primary):** Aircraft MRO
- **Country buyer:** EU
- **Buyer archetype:** EU aircraft MRO shop (engine condition and workscope planner)
- **Product type (rotation):** observation dashboard
- **Dataset used:** NASA C-MAPSS Turbofan Engine Degradation Simulation Data Set, NASA Ames PCoE, Saxena & Goebel 2008. Repo slice: first 30 rows of train_FD001.txt, engine 1 cycles 1-30 (`data/cmapss_slice.csv`). Full train_FD001 read during build: 20,631 rows, 100 engines, 26 columns.

## Problem
An aircraft MRO shop receives engine sensor snapshots and must decide which engines need a shop visit soon and which continue on routine service. The planner sees raw sensor columns and a spreadsheet, not a condition band. Planners therefore either over-inspect engines that still have margin or discover a degraded engine late. The shop needs a simple condition gate that turns one sensor snapshot into a band and one workscope action, without pretending to predict exact remaining life.

## Buyer
The buyer is the head of engine condition planning at an EU MRO shop. The user is a workscope planner. The economic buyer controls shop slots and inspection hours. EU was chosen because it hosts several independent MRO shops and airline engineering units under tight airworthiness documentation rules, so a transparent sensor-deviation index is easier to audit than a black-box prediction.

## Dataset
NASA C-MAPSS Turbofan Engine Degradation Simulation Data Set, NASA Ames PCoE, Saxena & Goebel 2008. The repo slice holds the first 30 rows of train_FD001.txt (engine 1, cycles 1-30) with columns unit, cycle, s2, s3, s4, s7, s11, s12, s14, s15. Full file read during build: 20,631 rows, 100 engines, cycle lengths 128 to 362. C-MAPSS is simulation data from NASA, not a real fleet; the product is a method proof and needs the shop's own sensor history before live use.

## AI feature
A reference-deviation condition index. BLADEWATCH computes the median and median absolute deviation for seven sensors (s2, s3, s4, s7, s11, s12, s15) from the training slice. For each snapshot it computes a deviation score per sensor, averages the top two, and assigns NORMAL below 3.0, MONITOR from 3.0, and SHOP from 6.0. Each response carries the top three deviating sensors and one action: routine operation, inspect within 10 cycles, or schedule engine shop inspection. The output states that it is not a remaining-useful-life claim.

## Prototype
`t3d3/bladewatch.py` holds validation, reference fitting and prediction. `python3 -m t3d3.cli bladewatch --data data/cmapss_slice.csv --record '{...}'` prints JSON. Input validation rejects bad unit or cycle values, out-of-range sensor values, non-numeric sensors, and missing fields. Tests are in `tests/test_bladewatch.py`. The upper-band test uses a reference-median record and a degraded record to exercise NORMAL and SHOP.

## PRD text
BLADEWATCH is an engine condition dashboard for an EU aircraft MRO shop. It reads one sensor snapshot from a CBMS-style export and returns a health score, a condition band, the top deviating sensors, and one workscope action. It does not replace the shop's airworthiness judgement and it does not publish a remaining-life number.

The flow has four steps. First, the shop builds a reference from a slice of its own healthy engine snapshots, giving a median and median absolute deviation for each of seven sensors. Second, each new engine snapshot enters the service from a nightly batch or a manual upload. Third, the service computes how far each sensor sits from the reference median in MAD units, then averages the two largest deviations into a health score. Fourth, the band maps to one action: NORMAL means routine operation; MONITOR means inspect within 10 cycles; SHOP means schedule an engine shop inspection. The planner reviews every SHOP and MONITOR action and records the outcome.

The first release is narrow. It uses seven sensors and no operating-regime clustering. Thresholds (3.0 and 6.0) are product defaults calibrated on the train_FD001 slice and must be re-tuned on the shop's own engine types. C-MAPSS is simulation data, so the pilot must not treat the slice numbers as a fleet result. The PRD also forbids any remaining-useful-life marketing claim, because the method measures sensor deviation only. A pilot adds a feedback field so planners can mark whether a flagged engine was found degraded at inspection.

A 60-day pilot succeeds when planners use the dashboard on every intake snapshot, agree with a sample of bands, and the head of condition planning asks to extend it to a second engine family.

## Pricing (EUR)
Proposed list prices for this product proof, not observed market prices: **EUR 6,500** one-time setup and reference calibration; **EUR 1,400 per month** per engine family node; **EUR 3 per evaluated snapshot** above 5,000 snapshots per month.

## GTM channel and first buyer archetype
Channel: direct pilot with the engine condition planning lead at an EU MRO shop, through one aviation maintenance software integrator. First buyer archetype: EU aircraft MRO shop.

## FDC creative asset idea
One-page brief text: title "A BAND BEFORE THE SHOP SLOT". Top line: "Raw sensors do not tell a planner which engine to open." Three boxes: "Compare to your own healthy reference", "Flag the top three sensors", "Get one workscope action". Footer: "Condition index only. Not a life prediction."

## Thinking skills (5)
Safety, Probabilistic, Systems, Constraint, Decision.

## Key insight
MRO planners adopt a condition tool faster when it promises a transparent deviation band and one action instead of an exact remaining-life number they cannot audit.

## Decision
Ship a seven-sensor deviation index with three bands and explicitly refuse to claim remaining useful life.

## Risk killed
The risk of planners trusting an unauditable life prediction is killed by a deterministic median and MAD reference plus a fixed non-RUL note on every output.

## Status
PASS. Prototype and tests run on the real 30-row C-MAPSS train_FD001 slice.
