# CTQ — Critical to Quality Tree
# Restaurant Billing System | TQM Project Q09

## Purpose
Translate **customer needs** into measurable quality requirements that the software must meet.

---

## CTQ Tree

```
CUSTOMER NEED: "Accurate, Fast, Reliable Restaurant Billing"
│
├── DRIVER 1: Billing Accuracy
│   │
│   ├── CTQ 1.1 — Zero billing errors
│   │   Metric : GST calculation error = 0%
│   │   Target : (Subtotal × 1.05) = Total — always
│   │   Q09    : test_billing.py::test_gst_calculation
│   │
│   ├── CTQ 1.2 — No empty-order bills
│   │   Metric : Bills generated for 0-item orders = 0
│   │   Target : 0 occurrences
│   │   Q09    : Empty-order guard in billing.generate()
│   │
│   └── CTQ 1.3 — Correct item prices
│       Metric : Unit price on invoice = menu price
│       Target : 100% match
│       Q09    : Price fetched from DB at order-item creation
│
├── DRIVER 2: Data Integrity
│   │
│   ├── CTQ 2.1 — No negative prices
│   │   Metric : Menu items with price ≤ 0 = 0
│   │   Target : 0 items
│   │   Q09    : require_positive_float() + DB CHECK constraint
│   │
│   ├── CTQ 2.2 — No invalid phone numbers
│   │   Metric : Customers with malformed phones = 0
│   │   Target : 100% 10-digit valid numbers
│   │   Q09    : validate_phone() regex
│   │
│   └── CTQ 2.3 — No zero/negative quantities
│       Metric : Order items with qty ≤ 0 = 0
│       Target : 0 items
│       Q09    : require_positive_int() + DB CHECK constraint
│
├── DRIVER 3: System Reliability
│   │
│   ├── CTQ 3.1 — No unhandled crashes
│   │   Metric : Unhandled 500 errors = 0
│   │   Target : 0 crashes visible to user
│   │   Q09    : try/except on all DB calls + 500.html handler
│   │
│   └── CTQ 3.2 — All errors logged
│       Metric : % of errors reaching error_logs table = 100%
│       Target : Every exception logged with timestamp + module
│       Q09    : error_logger.py called in every except block
│
└── DRIVER 4: Defect Management
    │
    ├── CTQ 4.1 — All bugs tracked
    │   Metric : Bugs in tracker / bugs reported = 100%
    │   Target : 0 untracked bugs
    │   Q09    : Bug Tracker UI + DB table
    │
    └── CTQ 4.2 — Tests pass on every commit
        Metric : pytest pass rate = 100%
        Target : 0 failing tests in CI
        Q09    : 22+ test cases across all modules
```

---

## CTQ Measurement Summary

| CTQ | Metric | Target | Current Status |
|-----|--------|--------|----------------|
| 1.1 | GST calculation errors | 0 | ✅ 0 |
| 1.2 | Empty-order bills | 0 | ✅ 0 |
| 1.3 | Price mismatch on invoice | 0 | ✅ 0 |
| 2.1 | Negative prices in DB | 0 | ✅ 0 |
| 2.2 | Invalid phone numbers | 0 | ✅ 0 |
| 2.3 | Invalid quantities | 0 | ✅ 0 |
| 3.1 | Unhandled 500 errors | 0 | ✅ 0 |
| 3.2 | Errors reaching log | 100% | ✅ 100% |
| 4.1 | Bug tracking coverage | 100% | ✅ 100% |
| 4.2 | pytest pass rate | 100% | ✅ 100% |
