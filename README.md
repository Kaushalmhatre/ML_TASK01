# Marketplace Delivery Performance Analysis — Task 1

## Objective
Calculate the courier-level on-time delivery rate for orders delivered in May 2026.

## Tools
- Python
- pandas
- matplotlib

## Run locally
1. Install dependencies:
   `pip install -r requirements.txt`
2. Place `task1_marketplace_delivery_sla_raw.csv` in this project folder.
3. Run:
   `python analysis.py`

The script writes the courier summary, eligible-order detail, and two charts to `outputs/`.

## Data handling assumptions
- The reporting month is based on `delivered_at` (May 2026), not `order_date`.
- Internal/test orders are excluded.
- Duplicate `order_id` records are reduced to the most recently updated record using `updated_at`.
- Courier name variations are standardized (for example, `shipquick` to `ShipQuick`).
- Rows without a delivery date, with non-delivered status, or with non-positive promised days are excluded.
- Negative transit durations are excluded as invalid.
- Payment status is not used as an eligibility condition because the task's metric definition does not specify it.

## Metric
`actual_transit_days = delivered_at - shipped_at`

An order is on time when `actual_transit_days <= promised_days`.

`on_time_rate = on_time_orders / eligible_orders`

## Important
This is a descriptive data-analysis task. The prompt does not ask for training or evaluating a predictive ML model.
