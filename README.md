# 🍽️ Spice Garden — Restaurant Billing System

> **BBAT104 TQM Project | Quality Goal: Q09 — Reduce Software Defects**

A full-stack Restaurant Billing System built with **Python + Flask + SQLite**, with TQM tools focused on software defect reduction, customer feedback, and continuous improvement. Features role-based portals, kitchen inventory management, billing, and a traceable defect corrective-action workflow.

---

## 📋 Table of Contents

1. [Project Overview](#-project-overview)
2. [Architecture](#-architecture)
3. [Folder Structure](#-folder-structure)
4. [8 Role-Based Portals](#-8-role-based-portals)
5. [Q09 Quality Features](#-q09-quality-features)
6. [System Flow Diagrams](#-system-flow-diagrams)
7. [TQM Methodology](#-tqm-methodology)
8. [Database Design](#-database-design)
9. [Getting Started](#-getting-started)
10. [Git History](#-git-history)

## 📄 Project Report

The formal [TQM project report](RBS_TQM_Project_Report.docx) follows the supplied report structure and documents the Restaurant Billing System, its requirements, software modules, TQM methods and evidence gaps. Student, guide and institution details remain editable placeholders. Draft HOQ mappings and provisional FMEA ratings are identified as estimates, not actual restaurant findings.

## 📊 TQM Review Workbook

The instructor review version is [RBS_TQM_Teacher_Review_Workbook.xlsx](RBS_TQM_Teacher_Review_Workbook.xlsx). It contains one combined **Stakeholder & FMEA** worksheet with 12 RBS needs, process-group traceability, 18 process-linked failure prompts, controls/Poka-Yoke, KPI evidence, provisional initial and residual FMEA S/O/D estimates, formula-driven initial and revised RPN, point reduction and percentage reduction, plus FR and NFR requirement text embedded in the process rows. Formula results are cached for previews and set to recalculate in Excel. Its second worksheet contains the 12-voice **House of Quality**, prefilled with clearly labeled project-mapping draft ratings and evidence prompts. FMEA scores and projected reduction are provisional planning estimates, not measured restaurant results. Validate them with process owners. HOQ ratings are draft mappings, not survey findings; validate them with stakeholders. The web app's Quality Dashboard lets authorized quality roles edit the same HOQ inputs and download an Excel copy synchronized to the saved ratings.

On 2027-01-01, `python -m pytest tests/ -q` completed with **111 passed and 0 failed**. The `Verification Evidence` worksheet records this run. Tests use isolated temporary SQLite databases; this result is software verification evidence, not restaurant pilot data. It does not validate FMEA occurrence or residual detection scores, so the workbook ratings remain provisional.

The `Dosa Cafe Demo` worksheet records an isolated local demo database with eight role accounts and **84 passed / 0 failed** web access and workflow checks. The synthetic flow created two Masala Dosa at ₹100 each, calculated ₹10 GST, and retained one bill after a duplicate submit. No customer feedback was submitted. Credentials are kept in the ignored `local_demo/Dosa_Cafe_Demo_Logins.txt` file. The desktop process launched, but its minimized window prevented a verified UI login. Cloud deployment remains pending a persistent database and tenant-aware deployment configuration.

The [39-slide TQM presentation](deliverables/RBS_TQM_Presentation_New.pptx) explains the project and all nine stakeholder roles in detail, maps the twelve VOC needs (V01–V12) to modules and evidence, and covers the draft HOQ, FMEA method, process controls, testing evidence, pilot plan, and improvement roadmap. It also includes the complete process flow, repository folder structure, Review 1 and Review 2 summaries, and clickable links to the workbook sections. HOQ priorities are project-derived draft ratings; collect stakeholder evidence before presenting them as validated survey results.

---

## 🎯 Project Overview

| Item | Detail |
|------|--------|
| **Course** | BBAT104 — Total Quality Management |
| **Quality Goal** | Q09 — Reduce Software Bugs / Defects |
| **Tech Stack** | Python 3.11 · Flask · SQLite3 · Jinja2 · Chart.js |
| **TQM Tools** | FMEA · SIPOC · CTQ · Pareto · Fishbone · PDCA · SQC |
| **Q09 Features** | Strict Validation · Exception Handling · Module Tests · Bug Tracker · Error Logs |
| **Roles** | System Admin · Developer · Owner · Manager · Chef · Counter · Waiter · Customer · Supplier |

---

## 🏗️ Architecture

```mermaid
flowchart TD
    subgraph CLIENT["🌐 Client Layer"]
        B["Browser"]
    end

    subgraph FRONTEND["🎨 frontend/ — Presentation Layer"]
        T["Jinja2 Templates\n(HTML pages)"]
        CSS["CSS Stylesheet\n(style.css)"]
        JS["JavaScript\n(main.js + Chart.js)"]
        IMG["Static Images\n(logo, dishes)"]
    end

    subgraph BACKEND["⚙️ backend/ — Application Layer"]
        subgraph ROUTES["routes/ — URL Handlers"]
            R1["auth.py"]
            R2["menu.py"]
            R3["orders.py"]
            R4["billing.py"]
            R5["inventory.py"]
            R6["dashboard.py"]
        end

        subgraph MODULES["modules/ — Business Logic"]
            M1["billing.py\nGST + Invoice"]
            M2["menu.py\nCRUD helpers"]
            M3["orders.py\nOrder flow"]
            M4["customers.py"]
        end

        subgraph QUALITY["quality/ — Q09 Features"]
            Q1["validator.py\nF1: Strict Validation"]
            Q2["exception_handler.py\nF2: Error Handling"]
            Q3["bug_tracker.py\nF4: Bug Tracker"]
            Q4["error_logger.py\nF5: Error Logs"]
        end

        subgraph TESTS["tests/ — Q09 F3"]
            TST["pytest suite\nunit + route tests"]
        end
    end

    subgraph DATA["💾 Data Layer"]
        DB[("restaurant.db\nSQLite")]
        LOG["logs/error.log"]
        SC["database/schema.sql"]
    end

    B -- "HTTP Request" --> ROUTES
    ROUTES -- "render_template()" --> T
    T -- "uses" --> CSS
    T -- "uses" --> JS
    T -- "includes" --> IMG
    T -- "HTML Response" --> B
    ROUTES -- "calls" --> MODULES
    ROUTES -- "validates via" --> Q1
    MODULES -- "read/write" --> DB
    Q2 -- "catches errors from" --> MODULES
    Q4 -- "writes to" --> LOG
    Q4 -- "writes to" --> DB
    TESTS -- "tests" --> MODULES
    TESTS -- "tests" --> Q1
    SC -- "defines schema for" --> DB

    style FRONTEND fill:#dbeafe,stroke:#3b82f6
    style BACKEND fill:#dcfce7,stroke:#16a34a
    style DATA fill:#fef3c7,stroke:#d97706
    style QUALITY fill:#fce7f3,stroke:#db2777
```

---

## 📁 Folder Structure

```
RBS/                                    ← Project Root
│
├── 📂 frontend/                        ← ALL PRESENTATION CODE
│   ├── templates/                      ← Jinja2 HTML (16 pages)
│   │   ├── base.html                   ← Master layout (sidebar + topbar)
│   │   ├── login.html                  ← 6-role login portal
│   │   ├── dashboard.html              ← Analytics dashboard
│   │   ├── menu.html                   ← Menu CRUD
│   │   ├── orders.html                 ← Order management
│   │   ├── billing.html                ← Invoice generation
│   │   ├── billing_history.html        ← Bill history
│   │   ├── customers.html              ← Customer CRUD
│   │   ├── inventory.html              ← Kitchen inventory (Chef)
│   │   ├── bugs.html                   ← Bug tracker
│   │   ← quality.html                 ← TQM charts
│   │   ├── activity.html               ← Audit log viewer
│   │   ├── logs.html                   ← Error logs (Dev only)
│   │   ├── settings.html               ← System config
│   │   ├── print_invoice.html          ← Print layout
│   │   ├── 404.html / 500.html         ← Error pages
│   ├── static/
│   │   ├── css/style.css               ← Global stylesheet (CSS variables)
│   │   ├── js/main.js                  ← Shared JavaScript
│   │   └── images/                     ← Logo + dish thumbnails
│   └── README.md                       ← Frontend documentation
│
├── 📂 backend/                         ← ALL SERVER-SIDE CODE
│   ├── __init__.py                     ← Flask app factory + RBAC decorators
│   ├── config.py                       ← Environment configuration
│   ├── routes/                         ← 13 Flask Blueprints (URL handlers)
│   ├── modules/                        ← Business logic (billing, orders, menu)
│   ├── database/
│   │   ├── db.py                       ← SQLite connection + seeder
│   │   └── schema.sql                  ← 9-table database DDL
│   ├── quality/                        ← Q09 TQM quality modules
│   │   ├── validator.py                ← Input validation (Poka-Yoke)
│   │   ├── exception_handler.py        ← Centralised error handling
│   │   ├── bug_tracker.py              ← Bug CRUD
│   │   └── error_logger.py             ← Persistent logging
│   ├── tests/                          ← pytest unit and route coverage
│   ├── reports/                        ← Pareto + Fishbone chart generators
│   └── README.md                       ← Backend documentation
│
├── 📂 app/                             ← Flask web app (live routes and templates)
│   ├── __init__.py                     ← Registered blueprints (points to frontend/)
│   ├── config.py
│   ├── routes/                         ← Active route handlers
│   ├── templates/ → frontend/templates ← (mirrors frontend)
│   └── static/   → frontend/static    ← (mirrors frontend)
│
├── 📂 docs/                            ← TQM Documentation
│   ├── FMEA.md                         ← Failure Mode & Effect Analysis
│   ├── SIPOC.md                        ← Supplier-Input-Process-Output-Customer
│   ├── CTQ.md                          ← Critical to Quality tree
│   ├── PDCA.md                         ← Plan-Do-Check-Act cycle
│   └── VOC_TQM_Presentation_Guide.md   ← Presenter notes, CTQs, metrics, chart rules
│
├── 📂 database/                        ← Shared DB layer (used by app/)
│   ├── db.py
│   └── schema.sql
│
├── 📂 quality/                         ← Shared quality layer (used by app/)
├── 📂 modules/                         ← Shared business logic (used by app/)
├── 📂 gui/                             ← Python desktop app (CustomTkinter)
├── 📂 tests/                           ← Active test suite
├── 📂 reports/output/                  ← Generated TQM charts
├── 📂 logs/                            ← Runtime error logs
│
├── run.py                              ← 🚀 Start the web server
├── requirements.txt                    ← Python dependencies
├── restaurant.db                       ← SQLite database file
└── README.md                           ← This file
```

---

## 🔐 8 Role-Based Portals

```mermaid
flowchart LR
    LOGIN["🔐 Web and desktop login\n9 stakeholder and system roles"]

    LOGIN --> ADM["🔐 System Admin"]
    LOGIN --> DEV["💻 Developer"]
    LOGIN --> OWN["🏪 Owner"]
    LOGIN --> CHF["👨‍🍳 Chef"]
    LOGIN --> MGR["📋 Manager"]
    LOGIN --> CTR["🧾 Counter"]
    LOGIN --> WTR["🍽️ Waiter"]
    LOGIN --> CUS["👤 Customer"]
    LOGIN --> SUP["🚚 Supplier"]

    ADM --> ADMP["Individual account lifecycle\nCreate · assign role · disable\nReset password · revoke sessions"]
    DEV --> DEVP["All pages\n+ Error Logs\n+ Debug Tools"]
    OWN --> OWNP["All pages\n+ Reports\n+ Settings"]
    CHF --> CHFP["Kitchen Inventory\nAdd / Use / Restock\nRaw Materials"]
    MGR --> MGRP["Operations\nMenu · Orders · Billing\nCustomers · Inventory"]
    CTR --> CTRP["Billing Counter\nOrders + Invoices\nonly"]
    WTR --> WTRP["Table Service\nView Menu\n+ Take Orders"]
    CUS --> CUSP["Own Orders\nBills + Order Feedback"]
    SUP --> SUPP["Supplier Process Feedback\nOwn Responses + Status"]
    MGR --> SQ["Supplier feedback review\nFollow-up owner + response"]

    style DEV fill:#3b82f6,color:#fff
    style OWN fill:#8b5cf6,color:#fff
    style CHF fill:#ef4444,color:#fff
    style MGR fill:#f59e0b,color:#fff
    style CTR fill:#10b981,color:#fff
    style WTR fill:#06b6d4,color:#fff
    style CUS fill:#14b8a6,color:#fff
    style SUP fill:#db2777,color:#fff
```

---

## 🛡️ Q09 Quality Features

```mermaid
flowchart TD
    Q09["Q09: Reduce Software Bugs"] --> F1 & F2 & F3 & F4 & F5

    F1["F1: Strict Validation\nquality/validator.py\nPoka-Yoke — reject bad input\nbefore it reaches the DB"]
    F2["F2: Exception Handling\nquality/exception_handler.py\ntry/except on every DB call\nFriendly user messages"]
    F3["F3: Automated Tests\ntests/*.py\nUnit + route coverage\nChecks expected behavior"]
    F4["F4: Bug Tracker\nquality/bug_tracker.py\nLog · Classify · Resolve\nBuilt into the UI"]
    F5["F5: Error Logs\nquality/error_logger.py\nPersistent DB + file log\nTimestamp + module + detail"]

    F1 --> PARETO["📊 Pareto Analysis\nWhich bugs occur most?"]
    F4 --> PARETO
    PARETO --> FISH["🐟 Fishbone Diagram\nRoot cause analysis"]
    FISH --> PDCA["🔄 PDCA Cycle\nPlan → Do → Check → Act"]
    PDCA --> F1

    style Q09 fill:#dc2626,color:#fff
    style F1 fill:#059669,color:#fff
    style F2 fill:#0891b2,color:#fff
    style F3 fill:#7c3aed,color:#fff
    style F4 fill:#d97706,color:#fff
    style F5 fill:#db2777,color:#fff
```

---

## 🔄 System Flow Diagrams

### Complete Order → Bill Flow

```mermaid
flowchart TD
    START(["👤 Customer Arrives"]) --> WT["Waiter signs in with assigned account"]
    WT --> NO["Creates New Order\nPOST /orders/create"]
    NO --> AI["Adds Items\nPOST /orders/<id>/add-item"]
    AI --> VAL{"Q09-F1\nValidation"}
    VAL -->|Invalid qty/item| ERR1["❌ Error shown\nOrder not modified"]
    VAL -->|Valid| SAVE["Item saved to\norder_items table"]
    SAVE --> MORE{"More\nItems?"}
    MORE -->|Yes| AI
    MORE -->|No| CTR["Counter signs in with assigned account"]
    CTR --> BILL["Go to Billing\n/billing/<order_id>"]
    BILL --> EMP{"Empty\nOrder?"}
    EMP -->|"Yes (BUG005 guard)"| ERR2["❌ Cannot bill\nempty order"]
    EMP -->|No| CALC["Calculate\nSubtotal + 5% GST"]
    CALC --> GEN["POST /billing/generate/<id>\nSave to bills table"]
    GEN --> INV["Invoice Generated\nPrint / View"]
    INV --> END(["✅ Customer Served"])

    style START fill:#10b981,color:#fff
    style END fill:#10b981,color:#fff
    style ERR1 fill:#ef4444,color:#fff
    style ERR2 fill:#ef4444,color:#fff
    style VAL fill:#f59e0b,color:#fff
```

### Authentication & Role Guard Flow

```mermaid
flowchart TD
    REQ["Browser Request\nto any URL"] --> CHK{"Session\nExists?"}
    CHK -->|No| LOGIN["Redirect to /login"]
    LOGIN --> CRED["Enter Username + Password"]
    CRED --> VLOG{"Valid\nCredentials?"}
    VLOG -->|No| LOGERR["❌ Error message\nLog failed attempt"]
    LOGERR --> CRED
    VLOG -->|Yes| SESS["Store in Session:\nuser id, username, role"]
    SESS --> RDR["Redirect to Dashboard"]

    CHK -->|Yes| ROLE{"@roles_required\nCheck role"}
    ROLE -->|Denied| DENY["🔒 Flash: Access Denied\nRedirect → Dashboard"]
    ROLE -->|Allowed| VIEW["Execute View\nRender Template"]

    style LOGIN fill:#3b82f6,color:#fff
    style DENY fill:#ef4444,color:#fff
    style VIEW fill:#10b981,color:#fff
```

### Chef Kitchen Inventory Flow

```mermaid
flowchart TD
    CHEF["👨‍🍳 Chef logs in"] --> INV["/inventory page"]
    INV --> ACT{"Action"}
    ACT -->|Add New Item| ADD["Fill: name, unit, qty, threshold"]
    ADD --> VADD{"Validate\nqty > 0?"}
    VADD -->|Invalid| AERR["❌ Validation error"]
    VADD -->|Valid| DBADD["INSERT kitchen_inventory"]

    ACT -->|Use / Consume| USE["Enter qty used"]
    USE --> VUSE{"qty used ≤\navailable?"}
    VUSE -->|No| UERR["❌ Not enough stock"]
    VUSE -->|Yes| DBUSE["UPDATE quantity - qty_used"]
    DBUSE --> LOWCHK{"qty ≤\nthreshold?"}
    LOWCHK -->|Yes| WARN["⚠️ Low Stock Warning\nshown in red"]
    LOWCHK -->|No| OK["✅ Stock updated"]

    ACT -->|Restock| RST["Enter qty to add"]
    RST --> VREST{"qty > 0?"}
    VREST -->|Invalid| RERR["❌ Validation error"]
    VREST -->|Valid| DBRST["UPDATE quantity + qty_add"]

    style CHEF fill:#ef4444,color:#fff
    style WARN fill:#f59e0b,color:#fff
    style AERR fill:#dc2626,color:#fff
```

---

## 🔬 TQM Methodology

### SIPOC Diagram

| **S**upplier | **I**nput | **P**rocess | **O**utput | **C**ustomer |
|---|---|---|---|---|
| Waiter / Counter | Customer order details | Order creation & billing | Invoice / Bill | Customer |
| Chef | Raw material usage | Kitchen inventory update | Stock status | Kitchen manager |
| Developer | Bug reports | Bug tracker + PDCA | Fixed software | All users |
| System | Validation rules | Input validation | Accepted/rejected data | Database |
| Flask routes | HTTP requests | Request processing | HTTP responses | Browser |

### CTQ Tree

```
Customer Need: Accurate & Fast Billing
│
├── CTQ 1: Bill must be error-free
│   ├── Metric: 0 billing calculation errors
│   └── Q09: GST validation + module tests
│
├── CTQ 2: No invalid data in DB
│   ├── Metric: invalid data entries reaching storage (baseline required)
│   └── Q09: Strict validator + DB constraints
│
├── CTQ 3: System must not crash
│   ├── Metric: 0 unhandled exceptions
│   └── Q09: Exception handling + error logs
│
└── CTQ 4: Defects tracked & resolved
    ├── Metric: dated resolution time and repeat-defect rate
    └── Q09: defect register + verified corrective actions + PDCA
```

### PDCA Cycle

```mermaid
flowchart LR
    P["📋 PLAN\nIdentify defect areas\nvia Pareto analysis\nSet quality targets"] -->
    D["🔨 DO\nImplement fixes:\n- Add validators\n- Add exception handlers\n- Write tests"] -->
    C["✅ CHECK\nRun pytest suite\nReview error logs\nCheck bug tracker"] -->
    A["🔄 ACT\nStandardise fixes\nUpdate documentation\nRepeat cycle"]
    A --> P
```

---

## 🗄️ Database Design

| Table | Purpose | Key Fields |
|-------|---------|------------|
| `users` | Authentication + roles | username, password, role |
| `menu_items` | Food catalogue | name, category, price, available |
| `customers` | Customer registry | name, phone, email |
| `orders` | Order header | customer_id, status |
| `order_items` | Order line items | order_id, menu_item_id, quantity, unit_price |
| `bills` | Finalised invoices | order_id, subtotal, gst_amount, total |
| `kitchen_inventory` | Raw material stock | item_name, unit, quantity, min_threshold |
| `bug_tracker` | Defect registry | bug_id, module, severity, status |
| `bug_status_history` | Status and corrective-action audit trail | bug_id, changed_by, changed_at, note |
| `customer_feedback` | One post-bill customer response per order | ratings, issue category, comment, submitted_at |
| `error_logs` | Runtime error log | level, module, message, timestamp |

Demo defects are labeled as sample data and excluded from quality metrics. Dashboard results show observed sample sizes; targets in CTQ are not treated as achieved until measurements are recorded.

---

## 🚀 Getting Started

### Prerequisites

```bash
Python 3.9+
pip
```

### Installation

```bash
# 1. Clone the repository
git clone https://github.com/Lokesh087/RBS.git
cd RBS

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the web server
python run.py

# 4. Open in browser
# http://127.0.0.1:5000
```

### Login Access

Accounts are provisioned for the local demonstration database. Ask the system administrator for an account; credentials are not displayed in the login UI or documentation.

### Running Tests

```bash
pytest tests/ -v
```

---

## 📸 Screenshots

| Page | Description |
|------|-------------|
| Login | Shared credential form; assigned role selects the portal after sign-in |
| Dashboard | Sales charts, top items, recent orders |
| Menu | Card grid with CRUD modals |
| Orders | Split-panel: order list + item builder |
| Billing | Live invoice preview with GST calculation |
| Inventory | Stock table with low-stock warnings in red |
| Quality | Pareto chart + Fishbone diagram |

---

## 📂 Git History

This project maintains a detailed commit history demonstrating incremental TQM quality improvements. See [GitHub](https://github.com/Lokesh087/RBS) for the full log.

```
feat: 6 role-based logins + RBAC + kitchen inventory + empty-order guard
feat: role-aware sidebar navigation
feat: empty-order billing guard (BUG005 prevention)
feat: role-based access control (roles_required decorator)
feat: web Flask migration (templates, static, blueprints)
feat: TQM quality modules (validator, exception handler, bug tracker, error logger)
feat: initial CRUD modules (menu, orders, billing, customers)
```

## 📊 TQM Planning Workbook

The earlier 13-tab workbook, [RBS_TQM_Stakeholder_FMEA_HOQ.xlsx](RBS_TQM_Stakeholder_FMEA_HOQ.xlsx), is retained as a previous draft. Use **RBS_TQM_Teacher_Review_Workbook.xlsx** above as the current review workbook because it follows the instructor's combined-sheet layout and shares its draft HOQ values with the web app.

---

## 🎓 Academic Information

- **Subject**: BBAT104 — Total Quality Management
- **Quality Goal**: Q09 — Reduce Software Defects
- **TQM Tools Applied**: FMEA, SIPOC, CTQ, Pareto Analysis, Fishbone Diagram, PDCA Cycle, SQC
- **Q09 Five Features**: Strict Validation · Exception Handling · Module Tests · Bug Tracker · Error Logs
- **GitHub**: [https://github.com/Lokesh087/RBS](https://github.com/Lokesh087/RBS)

---

<div align="center">
  <strong>🍽️ Spice Garden Restaurant Billing System</strong><br>
  Built with ❤️ for TQM Q09 | Python · Flask · SQLite · Jinja2
</div>
    style ADM fill:#0f766e,color:#fff





