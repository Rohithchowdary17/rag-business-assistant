# KPI Definitions Handbook

> Sample document — synthetic data created for demonstration purposes.

**Owner:** Business Analytics | **Version:** 6.0 | **Last updated:** 2026-09-30

## Purpose
This handbook is the single source of truth for how key performance indicators (KPIs) are defined and calculated. Dashboards and reports must use these definitions exactly; local variations are not permitted because they make cross-functional comparisons meaningless.

## Supply Chain KPIs
**On-Time In-Full (OTIF):** Percentage of customer order lines delivered on or before the confirmed delivery date and in the full confirmed quantity. Measured at order-line level. Target: 95 percent or above. Partial deliveries count as failures even if the balance arrives within the same week.

**Forecast Accuracy (MAPE):** Mean Absolute Percentage Error between the locked consensus forecast and actual shipments, measured monthly at product-family level. Target: below 20 percent. SKUs with zero actuals are excluded from the calculation but reported separately as forecast-without-demand.

**Inventory Turns:** Annualized cost of goods sold divided by average inventory value. Target: 6.0 turns or higher for finished goods. Measured monthly using a 12-month rolling average inventory.

**Days of Supply:** Current on-hand inventory divided by average daily demand over the trailing 90 days. Reported by product family. Families above 75 days of supply are flagged for excess review.

**Supplier On-Time Delivery:** Percentage of purchase-order lines received on or before the confirmed receipt date, allowing a tolerance of two business days early and zero days late. Target: 92 percent or above.

## Operations KPIs
**Order Cycle Time:** Median hours from order confirmation to shipment. Target: under 48 hours for stocked items.

**First-Pass Yield:** Percentage of units passing quality inspection without rework. Target: 98.5 percent or above.

**Pick Accuracy:** Correctly picked order lines divided by total picked lines. Target: 99.7 percent or above, measured by warehouse management system scan data.

## Commercial KPIs
**Gross Margin Percentage:** (Revenue minus cost of goods sold) divided by revenue. Reported by product family and customer segment. Freight-out is excluded from cost of goods sold for this metric and reported as a separate line.

**Customer Fill Rate:** Percentage of ordered units shipped on the first shipment against an order. Target: 97 percent or above. Fill rate differs from OTIF because it ignores delivery date.

## Governance
KPI definition changes require approval from the Business Analytics Manager and the metric owner, a version increment in this handbook, and a restatement note on affected dashboards. Historical data is not restated unless the change alters a reported value by more than 2 percent.
