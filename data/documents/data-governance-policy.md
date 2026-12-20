# Data Governance Policy

> Sample document — synthetic data created for demonstration purposes.

**Owner:** Data Governance Office | **Version:** 2.2 | **Last updated:** 2026-08-25

## Purpose
This policy establishes accountability for the quality, security, and appropriate use of company data. Reliable data is required for planning decisions, regulatory compliance, and customer trust.

## Data Ownership and Stewardship
Every critical data domain (customer, product, supplier, employee, financial) has a named data owner accountable for definitions and quality, and data stewards responsible for day-to-day maintenance. Master data changes — such as creating a new product or supplier record — follow the approval workflows in the relevant domain procedures. Business Analysts support stewards by documenting definitions in the data catalog.

## Data Classification
Data is classified into four levels. Public data may be shared externally. Internal data is for employees and authorized contractors. Confidential data (including pricing, margins, and unreleased financial results) is restricted to those with a business need. Restricted data (including personal data, payment card data, and credentials) requires encryption in transit and at rest, access logging, and Data Governance Office approval for any new use.

## Data Quality Standards
Critical data elements must meet quality thresholds measured monthly: completeness above 98 percent, validity above 99 percent, and duplicate rate below 0.5 percent. Quality failures are assigned to the data steward for remediation within 10 business days. Dashboards displaying data that fails quality thresholds must show a visible data-quality warning.

## Access Control
Access to business systems follows least-privilege principles and role-based permissions. Access is reviewed quarterly by system owners; dormant accounts unused for 90 days are disabled. Segregation of duties is enforced for financial processes: the same person may not create a supplier and approve payment to that supplier.

## Retention and Disposal
Financial records are retained for seven years. Customer transaction records are retained for five years after the last transaction. Employee records are retained for four years after employment ends. Data past its retention period is deleted or anonymized through the approved disposal process, with a certificate of destruction for restricted data.

## AI and Analytics Use
Company confidential or restricted data may not be entered into public AI tools. Approved internal AI assistants may process internal and confidential data within the company environment. Analytical models used for business decisions must be documented with purpose, data sources, owner, and validation approach in the model register.
