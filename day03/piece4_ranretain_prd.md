# Piece 4 PRD: RANRETAIN

- **Name:** RANRETAIN
- **Track / Piece:** Track 3 (AI-First Product Manager), Day 3 (2026-12-22), Piece 4
- **Industry (primary):** 5G / Open RAN
- **Country buyer:** Bahrain
- **Buyer archetype:** Bahrain 5G / Open RAN operator (consumer access and retention team)
- **Product type (rotation):** telecom tool
- **Dataset used:** Kaggle Telco Customer Churn (IBM sample), 7,043 rows, 21 columns. Repo slice: first 30 real rows (`data/telco_slice.csv`). Full file read during build: 7,043 rows, 1,869 churned, base rate 26.5%.

## Problem
A Bahrain 5G operator runs a standalone access network and wants two actions from one subscriber record: save subscribers who are about to leave, and upsell 5G home or fiber to stable subscribers who still sit on DSL or no fixed service. Today the retention and upsell teams work from separate lists. At-risk subscribers receive upsell calls and cancel; stable DSL subscribers never hear about 5G. The operator needs one triage service that decides the program before any agent calls.

## Buyer
The buyer is the head of consumer access or retention at a Bahrain 5G and Open RAN operator. The user is a retention agent or campaign manager. The economic buyer controls call-centre hours and 5G migration incentives. Bahrain was chosen because it has a compact set of licensed operators and a national push toward 5G and open radio access, so a short buyer list exists for migration and retention tools.

## Dataset
Kaggle Telco Customer Churn (IBM sample), 7,043 rows, 21 columns. This is a public subscription sample, not Bahrain operator data. The scorecard is a method proof and must be retrained on the operator's own records in the pilot. Full-file checks: Month-to-month churn 42.7%, Two year 2.8%; Fiber optic 41.9%, DSL 19.0%; electronic check 45.3%.

## AI feature
A smoothed naive-Bayes log-odds scorecard over six categorical fields and a tenure band. It returns a churn band (HIGH at 0.35 or above, WATCH from 0.15, LOW below 0.15), the top three drivers, and two outputs: a program (RETAIN, UPSELL, or HOLD) and one action. HIGH profiles get a save call, with a 5G contract offer for month-to-month profiles. LOW profiles on DSL or no fixed service get a 5G home and fiber upsell. LOW fiber profiles get no outreach. WATCH profiles get a support check-in before any upsell.

## Prototype
`t3d3/ranretain.py` holds validation, training and prediction. `python3 -m t3d3.cli ranretain --data data/telco_slice.csv --customer '{...}'` prints JSON. Bad input (unknown contract value, negative tenure, missing field) returns a clear error. Tests are in `tests/test_ranretain.py`.

## PRD text
RANRETAIN is a program triage tool for a Bahrain 5G and Open RAN operator. It reads one subscriber record and returns a churn band, a program label (RETAIN, UPSELL, or HOLD), one action, and the top three drivers. It runs beside the operator's CRM as a scoring service with a JSON interface and a CLI for pilot use.

The core flow has four steps. First, the operator exports or streams subscriber fields into the service. Second, the scorecard scores each record and assigns HIGH, WATCH, or LOW. Third, the program router separates the two commercial motions: HIGH and WATCH go to the RETAIN program with a save or support action; LOW goes to the UPSELL program only when the subscriber still has DSL or no fixed service; LOW fiber subscribers go to HOLD with no outreach. Fourth, the operator writes the program and action into the CRM task queue for an agent.

The first release is deliberately narrow. It uses six categorical fields and a tenure band. It does not price 5G plans and it does not predict upgrade revenue. Band thresholds (0.35 and 0.15) are product defaults to be re-tuned with the operator's own save-rate and upsell data. The score is a ranking signal, not a calibrated probability, so the agent sees the band, program, and drivers rather than a raw certainty number. The PRD requires a pilot check that UPSELL actions do not go to WATCH profiles, because an upsell call to a wavering subscriber can accelerate churn.

A 90-day pilot succeeds when agents work HIGH records first, the operator confirms the split between RETAIN and UPSELL matches its campaign rules, and the operator signs a monthly extension. No performance claim is made now.

## Pricing (BHD)
Proposed list prices for this product proof, not observed market prices: **BHD 1,600** one-time setup and CRM mapping; **BHD 380 per month** per operator node for up to 100,000 subscribers; **BHD 0.004 per scored subscriber per month** above 100,000. Self-hosted deployment is included.

## GTM channel and first buyer archetype
Channel: founder-led direct sales to the retention or access lead at a Bahrain 5G / Open RAN operator, plus one regional CRM integrator. First buyer archetype: Bahrain 5G / Open RAN operator.

## FDC creative asset text
One-page brief: title "ONE RECORD, TWO PROGRAMS". Top line: "Stop selling 5G to subscribers who are about to leave." Three boxes: "Route wavering profiles to save", "Route stable DSL profiles to 5G upsell", "Hold stable fiber profiles". Footer: "Advisory only. Agents decide."

## Thinking skills (5)
Decision, Probabilistic, Economic, Systems, Constraint.

## Key insight
Retention and upsell lists fail when they are built separately, so a single scorecard should route each subscriber to one program before an agent makes contact.

## Decision
Route LOW-risk DSL or no-service subscribers to 5G upsell, keep WATCH subscribers in retention, and block upsell offers for any profile above the WATCH floor.

## Risk killed
The risk of an upsell call accelerating churn is killed by making program routing depend on the churn band first and the service type second.

## Status
PASS. Prototype and tests run on the real 30-row Telco Customer Churn slice.
