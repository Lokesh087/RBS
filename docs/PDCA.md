# PDCA — Plan, Do, Check, Act
# Restaurant Billing System | TQM Goal Q09

PDCA is the review method for customer feedback, service quality, software defects, and risk controls. A cycle is complete only when the result has been measured over a stated period and its evidence is recorded.

## Working cycle record

| Field | Record for each cycle |
|---|---|
| Cycle ID / owner / dates | Identify the improvement and accountable reviewer |
| Plan | State the customer or process problem, baseline, metric, denominator, period, and target |
| Do | Record the change, responsible owner, and release or procedure reference |
| Check | Record follow-up value, sample size, period, evidence, and whether the target was met |
| Act | Standardize an effective change, adjust it if results are mixed, or start a new cycle if it failed |
| Risk follow-up | Update the related FMEA item and remaining risk |

## Current improvement controls

- Input validation and database constraints prevent selected invalid data from being saved.
- Automated tests cover important business logic; test results should be recorded per release before claiming a pass rate.
- The defect register now supports owner, impact, root cause, corrective action, preventive action, verification notes, affected version, and status history.
- A defect cannot be marked Fixed or Closed until root cause, correction, prevention, and verification are recorded.
- Customer ratings and issue categories can be submitted from a completed bill and reviewed with defect data.

These controls are in place, but they do not establish a before/after defect reduction by themselves. The starter defect entries are demo data and are excluded from project quality analytics.

## First measurement cycle to run

1. Collect customer ratings and defect reports over a defined operating period.
2. Report response count, billed-order count, rating averages, issue categories, defect counts, and dated resolution sample size.
3. Review the leading customer issue and defect categories with staff and identify a root cause.
4. Select one corrective and preventive action, assign an owner, and define the follow-up period.
5. Compare the same measure and denominator after the change; document evidence and update the relevant FMEA item.

## Statistical monitoring

Use time-ordered observations and an appropriate denominator, such as issues per 100 billed orders or escaped defects per release. Do not infer process stability or draw control limits until there are enough consistent observations. Keep raw counts, denominators, exclusions, and dates so results can be reproduced.
