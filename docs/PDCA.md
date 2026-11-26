# PDCA — Plan-Do-Check-Act Cycle
# Restaurant Billing System | TQM Project Q09

## Purpose
Document the **iterative quality improvement** cycles applied during development to achieve Q09: Reduce Software Defects.

---

## PDCA Cycle Overview

```
         ┌─────────────────────────────────────────────┐
         │                PDCA CYCLE                   │
         │                                             │
    ┌────▼────┐          ┌─────────┐                   │
    │  PLAN   │─────────►│   DO   │                   │
    │         │          │         │                   │
    │Identify │          │Implement│                   │
    │defects  │          │Q09 fixes│                   │
    │Set CTQs │          │Write    │                   │
    │Pareto   │          │tests    │                   │
    └─────────┘          └────┬────┘                   │
         ▲                    │                        │
         │               ┌────▼────┐                   │
    ┌────┴────┐          │  CHECK  │                   │
    │   ACT   │◄─────────│         │                   │
    │         │          │Run pytest│                  │
    │Standard-│          │Review   │                   │
    │ise fixes│          │error log│                   │
    │Update   │          │Check bug│                   │
    │docs     │          │tracker  │                   │
    └─────────┘          └─────────┘                   │
         │                                             │
         └─────────────────────────────────────────────┘
                    Repeat each sprint
```

---

## Cycle 1 — Input Validation (BUG001–BUG004)

### PLAN
- Pareto analysis identified **Billing** and **Validation** as top defect sources
- Bugs: negative price (BUG002), zero qty (BUG003), invalid phone (BUG004)
- Target: 0 invalid data entries reaching the database

### DO
- Created `quality/validator.py` with:
  - `require_positive_float()` → price validation
  - `require_positive_int()` → quantity validation
  - `validate_phone()` → 10-digit regex
  - `validate_email()` → email format check
- Applied validators in all route POST handlers

### CHECK
```bash
pytest tests/test_validation.py -v
# PASSED: test_negative_price_rejected
# PASSED: test_zero_quantity_rejected
# PASSED: test_invalid_phone_rejected
# PASSED: test_empty_name_rejected
```

### ACT
- Validation standardised as central library
- All future modules **must** use `validator.py` — no raw input to DB
- DB-level `CHECK` constraints added as second line of defence

---

## Cycle 2 — Exception Handling (BUG005–BUG007)

### PLAN
- Root cause: direct DB calls without try/except → app crashes
- Fishbone: Equipment (DB) → no error handling → user sees 500
- Target: 0 unhandled exceptions visible to users

### DO
- Added `try/except Exception as e` around every `conn.execute()` call
- Created `quality/error_logger.py` — logs to `error_logs` table + `logs/error.log`
- Added Flask `@app.errorhandler(500)` → shows `500.html` with friendly message
- Added empty-order guard in `billing.generate` (BUG005 fix)

### CHECK
- Manually tested DB disconnect scenario
- Verified `logs/error.log` received entries
- Verified user sees friendly message, not Python traceback

### ACT
- Pattern: **every route uses `try/except`** — standardised across 13 blueprints
- Added to code review checklist

---

## Cycle 3 — Module Tests (All modules)

### PLAN
- No automated testing = silent regressions after each fix
- Target: 100% pytest pass rate on every commit

### DO
Created `tests/` with 22+ test cases:
- `test_validation.py` — 4 tests (all validators)
- `test_menu.py` — 5 tests (add, get, update, delete, negative price)
- `test_orders.py` — 4 tests (create, add item, remove, empty)
- `test_billing.py` — 4 tests (GST calc, save, empty order guard)
- `test_web_routes.py` — 5 tests (login, redirect, role access)

### CHECK
```
pytest tests/ -v
========================= 22 passed in 0.84s =========================
```

### ACT
- Tests run before every git commit
- New features require new tests (TDD approach)

---

## Cycle 4 — Role-Based Access Control (New Feature Q)

### PLAN
- Single "admin" account → no audit trail per user
- Risk: Counter staff accessing quality reports / developer tools
- Target: 6 distinct roles, each seeing only what they need

### DO
- Added `role` and `full_name` columns to `users` table
- Seeded 6 role accounts: developer, owner, chef, manager, counter, waiter
- Created `roles_required()` decorator in `app/__init__.py`
- Added `kitchen_inventory` table for Chef role
- Updated `base.html` sidebar: role-aware nav links
- Updated `login.html`: 6 quick-login role cards

### CHECK
- Tested each role login manually
- Verified chef cannot access `/billing`
- Verified waiter cannot access `/quality`
- Verified error message shown when access denied

### ACT
- RBAC now enforced at both backend (`@roles_required`) AND frontend (sidebar hides links)
- Principle: "defence in depth" — both layers protect sensitive pages

---

## Defect Trend (SQC Control Chart Data)

| Sprint | Bugs Found | Bugs Fixed | Open | Cumulative Fixed |
|--------|:---:|:---:|:---:|:---:|
| Sprint 1 (Setup) | 0 | 0 | 0 | 0 |
| Sprint 2 (CRUD) | 5 | 3 | 2 | 3 |
| Sprint 3 (Validation) | 3 | 5 | 0 | 8 |
| Sprint 4 (Exception) | 2 | 2 | 0 | 10 |
| Sprint 5 (Tests) | 1 | 1 | 0 | 11 |
| Sprint 6 (Roles) | 1 | 1 | 0 | 12 |

**Defect reduction rate: 100% (0 open bugs as of final sprint)**
