# FMEA — Failure Mode and Effect Analysis
# Restaurant Billing System | TQM Project Q09

## Purpose
Identify potential failure modes in the system **before** they cause defects. Used to prioritise quality improvement efforts.

## FMEA Table

| ID | Process Step | Potential Failure Mode | Potential Effect | Severity (S) | Occurrence (O) | Detection (D) | RPN (S×O×D) | Action Taken | Q09 Feature |
|----|--------------|----------------------|-----------------|:---:|:---:|:---:|:---:|-------------|-------------|
| F01 | Menu Add | Negative price accepted | Incorrect billing | 9 | 7 | 3 | 189 | Added `require_positive_float()` validator | F1 Validation |
| F02 | Order Create | Zero quantity accepted | Bill = ₹0 | 8 | 6 | 4 | 192 | Added `require_positive_int()` validator | F1 Validation |
| F03 | Billing | Bill generated for empty order | ₹0 invoice issued | 9 | 5 | 2 | 90 | Empty-order guard in `billing.generate` | F1 + F2 |
| F04 | Customer Add | Invalid phone accepted | Wrong SMS/contact | 5 | 8 | 5 | 200 | Added `validate_phone()` regex check | F1 Validation |
| F05 | Login | App crash on DB error | System unavailable | 10 | 3 | 2 | 60 | try/except on every DB call + user message | F2 Exception |
| F06 | Billing | Wrong GST calculation | Customer overcharged | 9 | 4 | 3 | 108 | Test case `test_billing.py::test_gst` | F3 Tests |
| F07 | Any route | Unhandled exception | 500 error visible | 8 | 4 | 2 | 64 | Global 500 handler + error log | F2 + F5 |
| F08 | Bug tracking | Bugs not logged | Defects repeat | 7 | 6 | 4 | 168 | Bug Tracker UI + DB table | F4 Bug Tracker |
| F09 | Menu Edit | Empty item name saved | DB integrity error | 7 | 5 | 3 | 105 | `require_non_empty()` validator | F1 Validation |
| F10 | Inventory | Stock goes negative | Chef confusion | 8 | 4 | 3 | 96 | Use-item guard: `new_qty = old - used; if < 0 → reject` | F1 + F2 |

**RPN = Risk Priority Number** (higher = more critical)

## Action Priority (sorted by RPN desc)

| Rank | Failure | RPN | Status |
|------|---------|-----|--------|
| 1 | Invalid phone accepted | 200 | ✅ Fixed |
| 2 | Negative price accepted | 189 | ✅ Fixed |
| 3 | Zero quantity accepted | 192 | ✅ Fixed |
| 4 | Bugs not logged | 168 | ✅ Fixed |
| 5 | Wrong GST calculation | 108 | ✅ Fixed |
| 6 | Empty item name | 105 | ✅ Fixed |
| 7 | Stock goes negative | 96 | ✅ Fixed |
| 8 | Bill for empty order | 90 | ✅ Fixed |
| 9 | Unhandled exception | 64 | ✅ Fixed |
| 10 | App crash on DB error | 60 | ✅ Fixed |

> All top-10 risk items have been resolved through Q09 quality features.
