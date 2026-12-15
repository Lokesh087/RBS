# 🎨 Frontend — Spice Garden Restaurant Billing System

This folder contains **all UI/presentation layer** code: HTML templates, CSS styles, JavaScript, and image assets.

> [!NOTE]
> The frontend is rendered server-side using **Jinja2** (Flask's templating engine). There is no separate frontend build step — templates are served directly by the Flask backend.

---

## 📁 Folder Structure

```
frontend/
│
├── templates/                   ← Jinja2 HTML templates (one per page)
│   ├── base.html                ← Master layout (sidebar, topbar, flash messages)
│   ├── login.html               ← Shared login form with server-assigned role access
│   ├── dashboard.html           ← Executive overview with charts
│   ├── menu.html                ← Menu management (CRUD)
│   ├── orders.html              ← Order creation and item management
│   ├── billing.html             ← Invoice generation
│   ├── billing_history.html     ← All past bills
│   ├── customers.html           ← Customer management
│   ├── inventory.html           ← Chef's kitchen inventory tracker
│   ├── bugs.html                ← Bug tracker (Q09 feature)
│   ├── quality.html             ← TQM quality dashboard (Pareto, Fishbone)
│   ├── activity.html            ← Activity / audit logs
│   ├── logs.html                ← Error logs (developer only)
│   ├── settings.html            ← System settings
│   ├── customer_portal.html     ← Customer orders and order-linked feedback
│   ├── supplier_portal.html     ← Supplier process feedback
│   ├── supplier_quality_review.html ← Manager supplier follow-up
│   └── feedback.html            ← Public post-bill feedback
│   ├── print_invoice.html       ← Print-ready invoice layout
│   ├── 404.html                 ← Not Found error page
│   └── 500.html                 ← Internal Server Error page
│
├── static/
│   ├── css/
│   │   └── style.css            ← Global stylesheet (CSS variables, components)
│   ├── js/
│   │   └── main.js              ← Shared JS (sidebar toggle, search, password eye)
│   └── images/
│       ├── logo.png             ← Restaurant logo
│       ├── login_bg.png         ← Login hero background
│       ├── sidebar_banner.png   ← Sidebar footer banner
│       └── dishes/              ← Dish thumbnail images
│           ├── paneer_butter_masala.png
│           ├── masala_dosa.png
│           ├── veg_biryani.png
│           ├── pasta.png
│           ├── french_fries.png
│           └── cold_coffee.png
```

---

## 🖥️ Pages & Role Access

| Page | URL | Roles |
|------|-----|-------|
| Login | `/login` | Public |
| Dashboard | `/dashboard` | developer, owner, manager, counter, chef, waiter |
| Menu Management | `/menu` | developer, owner, manager, waiter |
| Order Management | `/orders` | developer, owner, manager, counter, waiter |
| Billing | `/billing` | developer, owner, manager, counter |
| Billing History | `/billing_history` | developer, owner, manager, counter |
| Customer Mgmt | `/customers` | developer, owner, manager |
| Kitchen Inventory | `/inventory` | developer, owner, manager, **chef** |
| Bug Tracker | `/bugs` | developer, owner, manager |
| Quality Dashboard | `/quality` | developer, owner, manager |
| Activity Logs | `/activity` | developer, owner, manager |
| Error Logs | `/logs` | **developer** only |
| System Settings | `/settings` | developer, owner, manager |
| Customer Portal | `/customer-portal` | customer |
| Supplier Portal | `/supplier-portal` | supplier |
| Supplier Quality Review | `/supplier-quality` | developer, owner, manager |

---

## 🎨 UI Architecture

```mermaid
flowchart TD
    A["Browser Request"] --> B["Flask Route Handler\n(backend/routes/*.py)"]
    B --> C["Jinja2 Template Engine"]
    C --> D["base.html\nMaster Layout"]
    D --> E["Sidebar Navigation\nRole-aware links"]
    D --> F["Topbar\nUser chip + search"]
    D --> G["Flash Messages\nSuccess / Error alerts"]
    D --> H["{% block content %}\nPage-specific HTML"]

    H --> I["menu.html"]
    H --> J["orders.html"]
    H --> K["billing.html"]
    H --> L["inventory.html"]
    H --> M["dashboard.html\nChart.js charts"]

    style A fill:#3b82f6,color:#fff
    style D fill:#10b981,color:#fff
    style H fill:#f59e0b,color:#fff
```

---

## 🎨 Styling System

`style.css` uses **CSS custom properties** for consistent theming:

```css
:root {
  --primary:        #107a4e;   /* Spice Garden brand green */
  --primary-hover:  #0d6640;
  --bg-page:        #f8fafb;   /* Light page background */
  --bg-card:        #ffffff;
  --border:         #e2e8f0;
  --text-primary:   #1e293b;
  --text-secondary: #64748b;
  --accent-green:   #34d399;
  --danger:         #ef4444;
  --warning:        #f59e0b;
  --success:        #10b981;
}
```

**Component classes:** `.card`, `.btn`, `.badge`, `.form-control`, `.data-table`, `.alert`, `.nav-link`

---

## 📐 Template Inheritance

```
base.html                     (layout shell)
├── login.html                (standalone – no sidebar)
├── dashboard.html
├── menu.html
├── orders.html
├── billing.html
├── billing_history.html
├── customers.html
├── inventory.html
├── bugs.html
├── quality.html
├── activity.html
├── logs.html
└── settings.html
```

Every child template uses:
```html
{% extends "base.html" %}
{% block title %}Page Title{% endblock %}
{% block content %}
  <!-- page content here -->
{% endblock %}
```

---

## 🔄 Data Flow (Frontend ↔ Backend)

```mermaid
sequenceDiagram
    actor User
    participant Browser
    participant Flask
    participant Jinja2
    participant DB as SQLite DB

    User->>Browser: Clicks "New Order"
    Browser->>Flask: POST /orders/create
    Flask->>DB: INSERT INTO orders
    DB-->>Flask: order_id
    Flask-->>Browser: redirect /orders/<id>
    Browser->>Flask: GET /orders/<id>
    Flask->>DB: SELECT order_items
    DB-->>Flask: rows
    Flask->>Jinja2: render_template("orders.html", ...)
    Jinja2-->>Browser: Rendered HTML
    Browser-->>User: Displays order page
```

---

> [!TIP]
> To add a new page: create `frontend/templates/mypage.html` extending `base.html`, add a route in `backend/routes/`, and register the Blueprint in `backend/__init__.py`.
