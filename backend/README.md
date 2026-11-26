# ⚙️ Backend — Spice Garden Restaurant Billing System

This folder contains **all server-side Python code**: API routes, business logic, database layer, quality modules, and tests.

> [!IMPORTANT]
> The backend is built with **Flask** (Python web framework) and **SQLite** (embedded database). No external database server is required.

---

## 📁 Folder Structure

```
backend/
│
├── __init__.py               ← Flask app factory + login_required + roles_required
├── config.py                 ← App configuration (SECRET_KEY, DB_PATH, etc.)
│
├── routes/                   ← URL handlers (Flask Blueprints)
│   ├── auth.py               ← /login, /logout
│   ├── dashboard.py          ← / and /dashboard
│   ├── menu.py               ← /menu (CRUD)
│   ├── orders.py             ← /orders (CRUD + item management)
│   ├── billing.py            ← /billing (generate + print invoice)
│   ├── billing_history.py    ← /billing_history
│   ├── customers.py          ← /customers (CRUD)
│   ├── inventory.py          ← /inventory (kitchen stock — Chef role)
│   ├── bugs.py               ← /bugs (Q09 Bug Tracker)
│   ├── quality.py            ← /quality (Pareto, Fishbone, PDCA)
│   ├── activity.py           ← /activity (audit log viewer)
│   ├── logs.py               ← /logs (error log viewer — Developer only)
│   └── settings.py           ← /settings (restaurant config)
│
├── modules/                  ← Business logic (pure Python, no Flask)
│   ├── billing.py            ← Bill calculation, GST, save/fetch bill
│   ├── customers.py          ← Customer CRUD helpers
│   ├── menu.py               ← Menu item CRUD helpers
│   └── orders.py             ← Order creation, item add/remove
│
├── database/
│   ├── db.py                 ← SQLite connection, init_db(), _seed_defaults()
│   └── schema.sql            ← Full DDL — all table definitions
│
├── quality/                  ← Q09 TQM quality features
│   ├── validator.py          ← Q09 F1: Strict input validation (Poka-Yoke)
│   ├── exception_handler.py  ← Q09 F2: Centralised exception handling
│   ├── bug_tracker.py        ← Q09 F4: Bug CRUD helpers
│   └── error_logger.py       ← Q09 F5: File + DB error logging
│
├── reports/
│   ├── defect_analysis.py    ← Pareto chart + Fishbone generator (Matplotlib)
│   └── output/               ← Generated chart images (.png)
│
└── tests/                    ← Q09 F3: Module tests (pytest)
    ├── conftest.py           ← Shared fixtures (temp DB, Flask test client)
    ├── test_validation.py    ← Validator unit tests
    ├── test_menu.py          ← Menu CRUD tests
    ├── test_orders.py        ← Order flow tests
    ├── test_billing.py       ← Billing calculation tests
    └── test_web_routes.py    ← Flask route integration tests
```

---

## 🔐 Role-Based Access Control (RBAC)

```mermaid
flowchart LR
    Login["fa:fa-lock Login"] --> Auth["Validate Credentials\nSQLite users table"]
    Auth --> Session["Store role in\nFlask Session"]
    Session --> Guard["roles_required() decorator\nchecks session role"]
    Guard -->|Allowed| View["Execute View Function\nReturn HTML"]
    Guard -->|Denied| Flash["Flash: Access Denied\nRedirect → Dashboard"]

    subgraph Roles["6 Roles & Permissions"]
        R1["💻 developer\nAll pages + Error Logs"]
        R2["🏪 owner\nAll pages"]
        R3["📋 manager\nOperations + Admin"]
        R4["👨‍🍳 chef\nKitchen Inventory only"]
        R5["🧾 counter\nOrders + Billing only"]
        R6["🍽️ waiter\nMenu view + Take order"]
    end
```

### Role Permission Matrix

| Module | developer | owner | manager | chef | counter | waiter |
|--------|:---------:|:-----:|:-------:|:----:|:-------:|:------:|
| Dashboard | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| Menu Management | ✅ | ✅ | ✅ | ❌ | ❌ | 👁 view |
| Order Management | ✅ | ✅ | ✅ | ❌ | ✅ | ✅ |
| Billing | ✅ | ✅ | ✅ | ❌ | ✅ | ❌ |
| Billing History | ✅ | ✅ | ✅ | ❌ | ✅ | ❌ |
| Customer Mgmt | ✅ | ✅ | ✅ | ❌ | ❌ | ❌ |
| Kitchen Inventory | ✅ | ✅ | ✅ | ✅ | ❌ | ❌ |
| Bug Tracker | ✅ | ✅ | ✅ | ❌ | ❌ | ❌ |
| Quality Dashboard | ✅ | ✅ | ✅ | ❌ | ❌ | ❌ |
| Activity Logs | ✅ | ✅ | ✅ | ❌ | ❌ | ❌ |
| Error Logs | ✅ | ❌ | ❌ | ❌ | ❌ | ❌ |
| System Settings | ✅ | ✅ | ✅ | ❌ | ❌ | ❌ |

---

## 🗄️ Database Schema

```mermaid
erDiagram
    users {
        int id PK
        text username
        text password
        text role
        text full_name
        datetime created_at
    }
    menu_items {
        int id PK
        text name
        text category
        real price
        int available
        datetime created_at
    }
    customers {
        int id PK
        text name
        text phone
        text email
        datetime created_at
    }
    orders {
        int id PK
        int customer_id FK
        text status
        datetime created_at
    }
    order_items {
        int id PK
        int order_id FK
        int menu_item_id FK
        int quantity
        real unit_price
    }
    bills {
        int id PK
        int order_id FK
        real subtotal
        real gst_rate
        real gst_amount
        real total
        datetime created_at
    }
    bug_tracker {
        int id PK
        text bug_id
        text module
        text description
        text severity
        text status
        datetime reported_at
    }
    error_logs {
        int id PK
        datetime timestamp
        text level
        text module
        text message
        text details
    }
    kitchen_inventory {
        int id PK
        text item_name
        text unit
        real quantity
        real min_threshold
        datetime updated_at
    }

    customers ||--o{ orders : "places"
    orders ||--|{ order_items : "contains"
    menu_items ||--o{ order_items : "referenced in"
    orders ||--o| bills : "generates"
```

---

## ⚙️ Request Lifecycle

```mermaid
flowchart TD
    REQ["HTTP Request"] --> SESS{"Session\nValid?"}
    SESS -->|No| REDIR["Redirect /login"]
    SESS -->|Yes| ROLE{"Role\nAllowed?"}
    ROLE -->|No| DENY["Flash: Access Denied\n→ Dashboard"]
    ROLE -->|Yes| VALID["Q09-F1: Validate Inputs\nvalidator.py"]
    VALID -->|Invalid| ERR["Flash Error\nReturn Form"]
    VALID -->|Valid| BIZ["Business Logic\nmodules/*.py"]
    BIZ --> DB["Q09-F2: DB Query\ndatabase/db.py\nwith try/except"]
    DB -->|Exception| LOG["Q09-F5: Log Error\nerror_logger.py"]
    LOG --> SHOW["Show friendly error\nto user"]
    DB -->|Success| RENDER["Render Template\nJinja2 → HTML"]
    RENDER --> RES["HTTP Response"]
```

---

## 🧪 Q09 Quality Features

| # | Feature | File(s) | Purpose |
|---|---------|---------|---------|
| F1 | **Strict Validation** | `quality/validator.py` | Reject bad inputs before they reach the DB (Poka-Yoke) |
| F2 | **Exception Handling** | `quality/exception_handler.py`, all routes | Catch all DB/runtime errors; show user-friendly messages |
| F3 | **Module Tests** | `tests/*.py` | Automated pytest suite — proves correctness |
| F4 | **Bug Tracker** | `quality/bug_tracker.py`, `routes/bugs.py` | Log, classify, track and resolve defects |
| F5 | **Error Logs** | `quality/error_logger.py` | Persistent error log to DB + `logs/error.log` |

### Running Tests

```bash
cd RBS
pytest tests/ -v --tb=short
```

Expected output:
```
tests/test_validation.py  ....   4 passed
tests/test_menu.py        .....  5 passed
tests/test_orders.py      ....   4 passed
tests/test_billing.py     ....   4 passed
tests/test_web_routes.py  .....  5 passed
========================= 22 passed in 0.84s =========================
```

---

## 🚀 API Endpoints Reference

| Method | URL | Handler | Description |
|--------|-----|---------|-------------|
| GET/POST | `/login` | `auth.login` | Authenticate user |
| GET | `/logout` | `auth.logout` | End session |
| GET | `/dashboard` | `dashboard.dashboard` | Home stats |
| GET | `/menu` | `menu.index` | List items |
| POST | `/menu/add` | `menu.add` | Add item |
| POST | `/menu/edit/<id>` | `menu.edit` | Update item |
| POST | `/menu/delete/<id>` | `menu.delete` | Remove item |
| GET | `/orders` | `orders.index` | List orders |
| POST | `/orders/create` | `orders.create` | New order |
| POST | `/orders/<id>/add-item` | `orders.add_item` | Add item to order |
| POST | `/orders/<id>/remove-item/<iid>` | `orders.remove_item` | Remove item |
| GET | `/billing/<id>` | `billing.index` | View invoice |
| POST | `/billing/generate/<id>` | `billing.generate` | Finalise bill |
| GET | `/billing/print/<id>` | `billing.print_invoice` | Print layout |
| GET | `/inventory` | `inventory.index` | Kitchen stock |
| POST | `/inventory/add` | `inventory.add` | Add ingredient |
| POST | `/inventory/use/<id>` | `inventory.use_item` | Consume stock |
| POST | `/inventory/restock/<id>` | `inventory.restock` | Add stock |
| GET | `/bugs` | `bugs.index` | Bug list |
| GET | `/quality` | `quality.index` | TQM charts |
| GET | `/logs` | `logs.index` | Error logs |

> [!TIP]
> All POST routes that modify data use `@login_required` and `@roles_required(...)` decorators to enforce authentication and authorization before any business logic runs.
