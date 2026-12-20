# User Acceptance Testing (UAT) Process Guide

> Sample document — synthetic data created for demonstration purposes.

**Owner:** Business Systems | **Version:** 4.1 | **Last updated:** 2026-10-02

## Purpose
This guide defines how business users validate system changes before production release. UAT confirms that a change meets documented business requirements and does not break existing processes. No change moves to production without UAT sign-off, except emergency fixes approved by the Change Advisory Board.

## Entry Criteria
UAT may begin only when: requirements are documented and approved by the business owner; the change has passed system testing in the QA environment; test data is loaded in the UAT environment; and test cases are written and reviewed. The Business Analyst coordinates entry-criteria verification and records it in the release checklist.

## Test Case Design
Each requirement must have at least one positive test case (the expected path) and, for critical requirements, one negative test case (invalid input or exception handling). Test cases specify preconditions, step-by-step actions, expected results, and the requirement ID they trace to. The Business Analyst maintains the requirements traceability matrix linking every requirement to its test cases and results.

## Execution and Defect Management
Testers execute cases in the UAT environment and record pass/fail with evidence screenshots for failures. Defects are logged with severity: Severity 1 (blocks a critical business process, no workaround), Severity 2 (major function impaired, workaround exists), Severity 3 (minor or cosmetic). Severity 1 and 2 defects must be fixed and retested before sign-off. Retesting includes regression checks on related scenarios identified by the Business Analyst.

## Sign-Off and Exit Criteria
UAT exit requires: 100 percent of planned test cases executed; at least 95 percent passed; zero open Severity 1 or 2 defects; and written sign-off from the business owner. Open Severity 3 defects may proceed to production only with a documented workaround and a target fix release agreed with the business owner.

## Roles
The Business Analyst plans UAT, writes or reviews test cases, coordinates testers, and reports daily progress during the test window. Business testers execute cases and confirm results reflect real operational scenarios. The business owner provides final sign-off. IT provides environment support and defect fixes within agreed turnaround times: Severity 1 within one business day, Severity 2 within three business days.

## Timeline
A standard UAT cycle runs 10 business days: two days for preparation and data validation, six days for execution, and two days for defect retest and sign-off. Compressed cycles require business-owner approval and a documented risk acceptance.
