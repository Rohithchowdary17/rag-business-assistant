# Demand Planning Standard Operating Procedure

> Sample document — synthetic data created for demonstration purposes.

**Owner:** Demand Planning Team | **Version:** 3.2 | **Last updated:** 2026-09-15

## Purpose
This procedure defines how the Demand Planning team produces, reviews, and publishes the rolling 18-month demand forecast used by supply planning, procurement, and finance. A consistent forecast cycle ensures all functions plan against a single agreed demand signal.

## Forecast Cycle and Timeline
The forecast cycle runs monthly. Statistical forecasts are generated on the first business day of the month using the previous 24 months of shipment history. Demand planners review and enrich the statistical baseline during business days 2–5, incorporating promotions, new product launches, and customer intelligence from sales. The consensus forecast meeting is held on business day 7, chaired by the Demand Planning Manager, with representatives from Sales, Marketing, and Finance. The approved forecast is published to the planning system on business day 8 and locked for the current month; changes after lock require Demand Planning Manager approval.

## Forecast Methods
Baseline forecasts use exponential smoothing for stable SKUs and a gradient-boosted model for SKUs with strong seasonality or promotion sensitivity. New products with less than six months of history use a like-item profile based on the closest comparable SKU, adjusted by the launch volume agreed with Marketing. Forecasters must document any manual override greater than 15 percent of the statistical baseline, including the business reason, in the planning system comment field.

## Accuracy Measurement
Forecast accuracy is measured monthly using Mean Absolute Percentage Error (MAPE) at the product-family level and forecast bias at the total-company level. The target is MAPE below 20 percent at family level and bias within plus or minus 5 percent. Persistent bias beyond 5 percent for three consecutive months triggers a root-cause review with Sales and Marketing.

## Roles and Responsibilities
Demand planners own SKU-level forecast quality. The Demand Planning Manager owns the consensus process and final sign-off. Sales owns customer-level intelligence and must submit major account changes at least five business days before the consensus meeting. Finance owns the revenue translation of the unit forecast for budgeting.

## Escalation
If a demand change greater than 25 percent for a top-50 SKU is identified after forecast lock, the demand planner escalates to the Demand Planning Manager within one business day. Approved emergency changes are communicated to Supply Planning the same day so material requirements can be re-run.
