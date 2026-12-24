# Piece 6 PRD: TABLEFLOW

- **Name:** TABLEFLOW
- **Track / Piece:** Track 3 (AI-First Product Manager), Day 3 (2026-12-22), Piece 6
- **Industry (primary):** Restaurants
- **Country buyer:** Monaco
- **Buyer archetype:** Monaco restaurant group (covers and staffing planner)
- **Product type (rotation):** observation dashboard
- **Dataset used:** Kaggle Hotel Booking Demand, Antonio, Almeida, Nunes, Data in Brief 2019, 119,390 rows, 32 columns. Repo slice: first 30 real rows, all Resort Hotel (`data/hotel_slice.csv`). Full file read during build: 119,390 rows, 44,224 cancelled, base rate 37.0%.

## Problem
A Monaco restaurant group plans covers and staff from partner-hotel booking counts and its own reservation book. When partner-hotel demand turns soft because long-lead agency bookings cancel late, the group has already rostered extra staff and prepped stock. When demand is firm, it sometimes under-staffs. The planner needs an early demand-confidence band from the partner-hotel booking pace, with one staffing action, before the roster cutoff.

## Buyer
The buyer is the operations director of a Monaco restaurant group. The user is the covers and staffing planner. The economic buyer controls weekly rosters and food cost. Monaco was chosen because the restaurant market depends heavily on hotel and event visitors, so a covers-plan tool can be sold through hotel partnerships to a short buyer list.

## Dataset
Kaggle Hotel Booking Demand, Antonio, Almeida, Nunes, Data in Brief 2019, 119,390 rows, 32 columns. The repo slice holds the first 30 real rows, all Resort Hotel, used as partner-hotel booking pace. Full-file checks: 119,390 rows, 37.0% cancel rate; Resort Hotel 27.8%; City Hotel 41.7%. The source file has a quirk: Non Refund rows are 99.4% cancelled. The product does not use deposit type to force any policy.

## AI feature
A smoothed naive-Bayes booking-risk scorecard over arrival month, market segment, deposit type, customer type, lead-time band, and special-request band. The service converts booking cancellation risk into a demand-confidence band: risk below 0.20 is FIRM_DEMAND with action to confirm extra staff and prep; risk from 0.20 to 0.35 is UNCERTAIN_DEMAND with action to hold the plan and review in 72 hours; risk at or above 0.35 is SOFT_DEMAND with action to prepare reduced covers. Every response returns the risk, the confidence, the top three drivers, and the action.

## Prototype
`t3d3/tableflow.py` holds validation, training and prediction. `python3 -m t3d3.cli tableflow --data data/hotel_slice.csv --booking '{...}'` prints JSON. Input validation rejects unknown months, bad segments or deposit types, negative lead time, empty references, and missing fields. Tests are in `tests/test_tableflow.py`.

## PRD text
TABLEFLOW is a covers-plan advisory dashboard for a Monaco restaurant group. It reads a partner-hotel booking pace summary for one arrival month and returns a demand-confidence band, one staffing action, and the top three drivers. It does not run the roster and it does not book staff. It sits beside the roster spreadsheet as a scoring service with a JSON interface and a CLI for pilot use.

The flow has four steps. First, the partner hotel or the group's reservations desk sends one summary record per arrival month and segment: arrival month, market segment, deposit type, customer type, lead time, and special requests. Second, the scorecard estimates cancellation risk for that pace. Third, the service turns risk into demand confidence, one minus risk, and maps it to a band: FIRM_DEMAND below 0.20 risk, UNCERTAIN_DEMAND from 0.20 to 0.35, SOFT_DEMAND at or above 0.35. Fourth, the planner applies one action before the weekly roster cutoff: confirm extra staff and prep, hold the plan and review in 72 hours, or prepare reduced covers.

The first release is narrow. It uses six partner-hotel booking fields and one scorecard. It does not forecast walk-ins, weather, or event tickets. Thresholds (0.20 and 0.35) are product defaults tuned on the Resort Hotel slice and must be re-tuned with the group's own covers history. The score is a ranking signal, not a calibrated probability. The PRD records the source-file quirk that Non Refund rows cancel at 99.4% and forbids the service from using deposit type to force a policy. The planner always makes the final staffing call.

A 90-day pilot succeeds when the planner reviews the band before each roster cutoff, the group finds the drivers useful on a sample of weeks, and the operations director asks to extend the dashboard to a second venue.

## Pricing (EUR)
Proposed list prices for this product proof, not observed market prices: **EUR 2,400** one-time setup and partner-hotel export mapping; **EUR 480 per month** per venue; **EUR 0.05 per evaluated booking summary** above 2,000 per month.

## GTM channel and first buyer archetype
Channel: founder-led direct sales to the operations director of a Monaco restaurant group, through one hotel partner that already shares booking pace. First buyer archetype: Monaco restaurant group.

## FDC creative asset idea
One-page brief text: title "ROSTER FOR THE DEMAND YOU WILL HAVE". Top line: "Partner-hotel cancellations should not surprise the kitchen." Three boxes: "Read the booking pace", "Get a demand-confidence band", "Act before the roster cutoff". Footer: "Advisory only. The planner decides."

## Thinking skills (5)
Sequential, Economic, Empathy, Probabilistic, Decision.

## Key insight
A restaurant planner does not need a hotel cancellation model; the planner needs a demand-confidence band and one staffing action delivered before the weekly roster cutoff.

## Decision
Convert partner-hotel cancellation risk into a three-band demand-confidence signal and keep the final staffing decision with the planner.

## Risk killed
The risk of the source-data deposit quirk driving bad policy is killed by keeping deposit type as an input signal only and never turning it into an automatic rule.

## Status
PASS. Prototype and tests run on the real 30-row Hotel Booking Demand slice.
