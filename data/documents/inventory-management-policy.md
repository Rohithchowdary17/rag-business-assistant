# Inventory Management Policy

> Sample document — synthetic data created for demonstration purposes.

**Owner:** Supply Planning | **Version:** 3.7 | **Last updated:** 2026-08-18

## Purpose
This policy balances product availability against working capital by defining how inventory levels are set, reviewed, and corrected across raw materials, work in progress, and finished goods.

## Safety Stock and Reorder Points
Safety stock is calculated statistically using demand variability and supplier lead-time variability, targeting a 95 percent service level for A-class items, 90 percent for B-class, and 85 percent for C-class. ABC classification is refreshed quarterly based on annual consumption value: A items are the top 70 percent of value, B the next 20 percent, and C the remaining 10 percent. Reorder points equal average daily demand multiplied by lead time, plus safety stock, and are recalculated monthly in the planning system.

## Cycle Counting
Inventory accuracy is maintained through cycle counting rather than a single annual stocktake. A-class items are counted monthly, B-class quarterly, and C-class twice per year. The target inventory record accuracy is 98 percent or above. Count variances above 2 percent of item value require root-cause investigation by the warehouse lead within three business days.

## Excess and Obsolescence
Items with more than 180 days of supply and no forecast demand in the next two quarters are classified as excess and reviewed monthly by Supply Planning and Finance. Obsolete inventory is provisioned at 100 percent of cost after 12 months without movement, unless a documented recovery plan exists. Disposal of obsolete stock above $10,000 in value requires Finance approval.

## Inventory Targets and Review
Total inventory value is reviewed monthly against the working-capital target in the Sales and Operations Planning meeting. Finished-goods days of supply above 75 days at family level triggers an action plan from the supply planner, which may include production rescheduling, promotion support, or transfer between distribution centers.

## Stock Adjustments
All inventory adjustments require a reason code in the warehouse management system. Adjustments above $5,000 require Warehouse Manager approval; adjustments above $25,000 also require Finance approval. Adjustment history is audited quarterly by Internal Audit.
