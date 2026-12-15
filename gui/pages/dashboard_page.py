# gui/pages/dashboard_page.py – Modern Executive Dashboard for Spice Garden
import datetime
import os
import customtkinter as ctk
import matplotlib
matplotlib.use("TkAgg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from gui.theme import *
from gui.components import Card, StatCard, Badge
from database.db import get_connection
from modules.billing import get_dashboard_stats
from quality.error_logger import log_error


class DashboardPage(ctk.CTkFrame):
    def __init__(self, master, user=None):
        super().__init__(master, fg_color=BG_PAGE)
        self.user = user or {}
        self._fig1 = None
        self._fig2 = None
        self._build()
        self._refresh()

    def _build(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        # ── 1. Header ──────────────────────────────────────────────────────────
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=24, pady=(20, 10))
        header.grid_columnconfigure(0, weight=1)

        left_h = ctk.CTkFrame(header, fg_color="transparent")
        left_h.pack(side="left")
        ctk.CTkLabel(left_h, text="📊  Dashboard", font=FONT_TITLE, text_color=TEXT_PRI).pack(anchor="w")
        ctk.CTkLabel(
            left_h,
            text=f"Welcome back, {self.user.get('username', 'team member').title()}. Here is today's recorded activity.",
            font=FONT_BODY, text_color=TEXT_SEC
        ).pack(anchor="w", pady=(2, 0))

        right_h = ctk.CTkFrame(header, fg_color="transparent")
        right_h.pack(side="right")

        today_str = datetime.date.today().strftime("%b %d, %Y")
        date_pill = ctk.CTkFrame(right_h, fg_color=BG_CARD, border_color=BORDER, border_width=1, corner_radius=8)
        date_pill.pack(side="left", padx=(0, 10))
        ctk.CTkLabel(date_pill, text=f"📅  {today_str}", font=FONT_SMALL, text_color=TEXT_PRI).pack(padx=12, pady=6)

        ctk.CTkButton(
            right_h, text="➕ Create New Order", font=FONT_H3, fg_color=PRIMARY,
            hover_color=PRIMARY_HOVER, height=36, corner_radius=8,
            command=self._go_new_order
        ).pack(side="left")

        # ── 2. Scrollable Body ─────────────────────────────────────────────────
        self.scroll = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.scroll.grid(row=1, column=0, sticky="nsew", padx=24, pady=(0, 20))
        self.scroll.grid_columnconfigure((0, 1), weight=1)

    def _refresh(self):
        for w in self.scroll.winfo_children():
            w.destroy()

        if self._fig1:
            plt.close(self._fig1)
        if self._fig2:
            plt.close(self._fig2)

        data = self._fetch_live_data()

        # ── Metric Cards Row ──
        metrics_frame = ctk.CTkFrame(self.scroll, fg_color="transparent")
        metrics_frame.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 14))
        metrics_frame.grid_columnconfigure((0, 1, 2, 3), weight=1)

        StatCard(
            metrics_frame, title="Today's Sales", value=f"₹ {data['today_sales']:,.2f}",
            icon="💰", trend_text="Recorded bills for today", trend_color=TEXT_SEC,
            accent_color=PRIMARY, icon_bg=PRIMARY_LIGHT
        ).grid(row=0, column=0, padx=(0, 8), sticky="ew")

        StatCard(
            metrics_frame, title="Bills Generated", value=str(data["bills_count"]),
            icon="🧾", trend_text="All recorded invoices", trend_color=TEXT_SEC,
            accent_color="#EF4444", icon_bg="#FEE2E2"
        ).grid(row=0, column=1, padx=4, sticky="ew")

        StatCard(
            metrics_frame, title="Menu Items", value=str(data["menu_count"]),
            icon="🍽", trend_text="Active food catalog", trend_color=INFO,
            accent_color=INFO, icon_bg=INFO_BG
        ).grid(row=0, column=2, padx=4, sticky="ew")

        StatCard(
            metrics_frame, title="Total Customers", value=str(data["customers_count"]),
            icon="👥", trend_text="Customer records", trend_color=TEXT_SEC,
            accent_color=WARNING, icon_bg=WARNING_BG
        ).grid(row=0, column=3, padx=(8, 0), sticky="ew")

        # ── Charts Row ──
        charts_frame = ctk.CTkFrame(self.scroll, fg_color="transparent")
        charts_frame.grid(row=1, column=0, columnspan=2, sticky="ew", pady=(0, 14))
        charts_frame.grid_columnconfigure(0, weight=65)
        charts_frame.grid_columnconfigure(1, weight=35)

        # Chart 1: Sales Trend
        self._build_sales_chart_card(charts_frame, data["days"], data["day_sales"], data["day_bills"])

        # Chart 2: Order Distribution Donut
        self._build_order_distribution_card(charts_frame, data["open_orders_count"], data["closed_orders_count"])

        # ── Tables Row ──
        tables_frame = ctk.CTkFrame(self.scroll, fg_color="transparent")
        tables_frame.grid(row=2, column=0, columnspan=2, sticky="ew", pady=(0, 14))
        tables_frame.grid_columnconfigure((0, 1), weight=1)

        # Top 5 Menu Items
        self._build_top_items_card(tables_frame, data["top_items"])

        # Recent Orders
        self._build_recent_orders_card(tables_frame, data["recent_orders"])

        # ── Bottom Row: Quick Actions & System Status ──
        bottom_frame = ctk.CTkFrame(self.scroll, fg_color="transparent")
        bottom_frame.grid(row=3, column=0, columnspan=2, sticky="ew", pady=(0, 10))
        bottom_frame.grid_columnconfigure(0, weight=60)
        bottom_frame.grid_columnconfigure(1, weight=40)

        self._build_quick_actions(bottom_frame)
        self._build_system_status(bottom_frame, data["open_bugs_count"])

    # ── Live Data Queries ──────────────────────────────────────────────────────
    def _fetch_live_data(self):
        res = {
            "today_sales": 0.0,
            "bills_count": 0,
            "menu_count": 0,
            "customers_count": 0,
            "open_bugs_count": 0,
            "days": [],
            "day_sales": [],
            "day_bills": [],
            "open_orders_count": 0,
            "closed_orders_count": 0,
            "top_items": [],
            "recent_orders": [],
        }

        try:
            conn = get_connection()

            # Today sales
            row = conn.execute("SELECT COALESCE(SUM(total), 0) FROM bills WHERE DATE(created_at) = DATE('now')").fetchone()
            today_val = row[0] if row else 0.0
            res["today_sales"] = today_val

            # Counts
            res["bills_count"] = conn.execute("SELECT COUNT(*) FROM bills").fetchone()[0]
            res["menu_count"] = conn.execute("SELECT COUNT(*) FROM menu_items").fetchone()[0]
            res["customers_count"] = conn.execute("SELECT COUNT(*) FROM customers").fetchone()[0]
            res["open_bugs_count"] = conn.execute("SELECT COUNT(*) FROM bug_tracker WHERE status = 'Open' AND is_sample=0").fetchone()[0]
            statuses = conn.execute("SELECT SUM(CASE WHEN status='open' THEN 1 ELSE 0 END), SUM(CASE WHEN status='closed' THEN 1 ELSE 0 END) FROM orders").fetchone()
            res["open_orders_count"] = statuses[0] or 0
            res["closed_orders_count"] = statuses[1] or 0

            # Last 7 days labels
            days = []
            day_sales = []
            day_bills = []
            for i in range(6, -1, -1):
                d = datetime.date.today() - datetime.timedelta(days=i)
                d_str = d.strftime("%b %d")
                days.append(d_str)

                # Query actual DB for that date
                iso_d = d.isoformat()
                s_row = conn.execute("SELECT COALESCE(SUM(total), 0), COUNT(*) FROM bills WHERE DATE(created_at) = ?", (iso_d,)).fetchone()
                val = s_row[0] if s_row else 0
                cnt = s_row[1] if s_row else 0
                day_sales.append(val)
                day_bills.append(cnt)

            res["days"] = days
            res["day_sales"] = day_sales
            res["day_bills"] = day_bills

            # Top 5 items
            item_rows = conn.execute("""
                SELECT m.name, m.category,
                       SUM(oi.quantity) as orders_cnt,
                       ROUND(SUM(oi.quantity * oi.unit_price), 2) as rev
                FROM menu_items m
                JOIN order_items oi ON oi.menu_item_id = m.id
                JOIN bills b ON b.order_id=oi.order_id
                GROUP BY m.id
                ORDER BY orders_cnt DESC, rev DESC
                LIMIT 5
            """).fetchall()
            res["top_items"] = [dict(r) for r in item_rows]

            # Recent orders
            order_rows = conn.execute("""
                SELECT o.id, o.status, o.created_at,
                       COALESCE(c.name, 'Walk-in') as customer_name,
                       COALESCE(b.total, 0) as total
                FROM orders o
                LEFT JOIN customers c ON c.id = o.customer_id
                LEFT JOIN bills b ON b.order_id = o.id
                ORDER BY o.created_at DESC
                LIMIT 5
            """).fetchall()
            res["recent_orders"] = [dict(r) for r in order_rows]

            conn.close()
        except Exception as e:
            log_error("Dashboard", "Failed to load dashboard data", str(e))

        return res

    # ── Chart 1: Sales Overview ────────────────────────────────────────────────
    def _build_sales_chart_card(self, parent, days, day_sales, day_bills):
        card = Card(parent)
        card.grid(row=0, column=0, sticky="nsew", padx=(0, 8))

        c_header = ctk.CTkFrame(card, fg_color="transparent")
        c_header.pack(fill="x", padx=16, pady=(16, 4))
        ctk.CTkLabel(c_header, text="📈  Recorded Sales (Last 7 Days)", font=FONT_H2, text_color=TEXT_PRI).pack(side="left")

        # Matplotlib Dual-Axis (Bar for Sales, Line for Bills)
        fig, ax1 = plt.subplots(figsize=(6.2, 2.7), dpi=100)
        fig.patch.set_facecolor("#FFFFFF")
        ax1.set_facecolor("#FFFFFF")

        ax2 = ax1.twinx()
        ax2.set_facecolor("#FFFFFF")

        x_indices = range(len(days))
        ax1.bar(x_indices, day_sales, width=0.45, color="#10B981", alpha=0.85, label="Sales (₹)", zorder=3)
        ax2.plot(x_indices, day_bills, color="#064E3B", marker="o", linewidth=2.2, markersize=5, label="Number of Bills", zorder=4)

        ax1.set_xticks(x_indices)
        ax1.set_xticklabels(days, fontsize=8, color="#64716A")
        ax1.tick_params(axis="y", colors="#64716A", labelsize=8)
        ax2.tick_params(axis="y", colors="#64716A", labelsize=8)

        for spine in ["top", "left", "right"]:
            ax1.spines[spine].set_visible(False)
            ax2.spines[spine].set_visible(False)
        ax1.spines["bottom"].set_color("#DFE9E3")

        ax1.grid(axis="y", linestyle="--", alpha=0.3, color="#CBD5E1")
        fig.tight_layout()

        canvas = FigureCanvasTkAgg(fig, master=card)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True, padx=12, pady=(0, 12))
        self._fig1 = fig

    # ── Chart 2: Order Type Donut ──────────────────────────────────────────────
    def _build_order_distribution_card(self, parent, open_orders, closed_orders):
        card = Card(parent)
        card.grid(row=0, column=1, sticky="nsew", padx=(8, 0))

        c_header = ctk.CTkFrame(card, fg_color="transparent")
        c_header.pack(fill="x", padx=16, pady=(16, 4))
        ctk.CTkLabel(c_header, text="🍩  Open / Closed Orders", font=FONT_H2, text_color=TEXT_PRI).pack(side="left")

        fig, ax = plt.subplots(figsize=(3.8, 2.7), dpi=100)
        fig.patch.set_facecolor("#FFFFFF")
        ax.set_facecolor("#FFFFFF")

        values = [open_orders, closed_orders]
        labels = ["Open", "Closed"]
        colors = ["#F59E0B", "#10B981"]
        if sum(values):
            _, _, autotexts = ax.pie(
                values, autopct="%1.0f%%", startangle=140, colors=colors,
                pctdistance=0.75, wedgeprops=dict(width=0.4, edgecolor="#FFFFFF", linewidth=2)
            )
            for at in autotexts:
                at.set_fontsize(8)
                at.set_color("white")
                at.set_weight("bold")
            ax.text(0, 0, f"{sum(values)}\nOrders", ha="center", va="center", fontsize=10, weight="bold", color="#17211D")
            ax.legend(labels, loc="lower center", bbox_to_anchor=(0.5, -0.15), ncol=2, frameon=False, fontsize=8)
        else:
            ax.text(0, 0, "No order data\nrecorded", ha="center", va="center", fontsize=10, color="#64716A")
        fig.tight_layout()

        canvas = FigureCanvasTkAgg(fig, master=card)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True, padx=12, pady=(0, 12))
        self._fig2 = fig

    # ── Table 1: Top 5 Menu Items ──────────────────────────────────────────────
    def _build_top_items_card(self, parent, items):
        card = Card(parent)
        card.grid(row=0, column=0, sticky="nsew", padx=(0, 8))

        th = ctk.CTkFrame(card, fg_color="transparent")
        th.pack(fill="x", padx=16, pady=(16, 8))
        ctk.CTkLabel(th, text="🔥  Top 5 Menu Items by Billed Sales", font=FONT_H2, text_color=TEXT_PRI).pack(side="left")

        # Table header
        cols = [("#", 30), ("Item Name", 160), ("Category", 100), ("Orders", 60), ("Revenue (₹)", 90)]
        hr = ctk.CTkFrame(card, fg_color=BG_CARD_ALT, corner_radius=6, height=32)
        hr.pack(fill="x", padx=16, pady=(0, 4))
        for col_name, w in cols:
            ctk.CTkLabel(hr, text=col_name, font=FONT_SMALL_BOLD, text_color=TEXT_SEC, width=w, anchor="w").pack(side="left", padx=4)

        for i, item in enumerate(items):
            row_bg = BG_CARD if i % 2 == 0 else BG_CARD_ALT
            row = ctk.CTkFrame(card, fg_color=row_bg, corner_radius=6, height=36)
            row.pack(fill="x", padx=16, pady=2)
            row.pack_propagate(False)

            ctk.CTkLabel(row, text=str(i + 1), font=FONT_SMALL, text_color=TEXT_SEC, width=30, anchor="w").pack(side="left", padx=4)
            ctk.CTkLabel(row, text=item["name"], font=FONT_SMALL_BOLD, text_color=TEXT_PRI, width=160, anchor="w").pack(side="left", padx=4)

            cat_box = ctk.CTkFrame(row, fg_color="transparent", width=100)
            cat_box.pack(side="left", padx=4)
            Badge(cat_box, text=item["category"], fg_color=PRIMARY_LIGHT, text_color=PRIMARY).pack(anchor="w")

            ctk.CTkLabel(row, text=str(item["orders_cnt"]), font=FONT_SMALL, text_color=TEXT_PRI, width=60, anchor="w").pack(side="left", padx=4)
            ctk.CTkLabel(row, text=f"₹ {item['rev']:,.2f}", font=FONT_SMALL_BOLD, text_color=PRIMARY, width=90, anchor="w").pack(side="left", padx=4)

        ctk.CTkFrame(card, height=8, fg_color="transparent").pack()

    # ── Table 2: Recent Orders ─────────────────────────────────────────────────
    def _build_recent_orders_card(self, parent, orders):
        card = Card(parent)
        card.grid(row=0, column=1, sticky="nsew", padx=(8, 0))

        th = ctk.CTkFrame(card, fg_color="transparent")
        th.pack(fill="x", padx=16, pady=(16, 8))
        ctk.CTkLabel(th, text="🕒  Recent Orders", font=FONT_H2, text_color=TEXT_PRI).pack(side="left")
        ctk.CTkButton(
            th, text="View All →", font=FONT_TINY, fg_color="transparent",
            text_color=PRIMARY, hover_color="#E8F7EE", width=70, height=24,
            command=self._go_orders
        ).pack(side="right")

        cols = [("#", 30), ("Order No.", 80), ("Customer", 130), ("Status", 80), ("Amount (₹)", 80)]
        hr = ctk.CTkFrame(card, fg_color=BG_CARD_ALT, corner_radius=6, height=32)
        hr.pack(fill="x", padx=16, pady=(0, 4))
        for col_name, w in cols:
            ctk.CTkLabel(hr, text=col_name, font=FONT_SMALL_BOLD, text_color=TEXT_SEC, width=w, anchor="w").pack(side="left", padx=4)

        for i, o in enumerate(orders):
            row_bg = BG_CARD if i % 2 == 0 else BG_CARD_ALT
            row = ctk.CTkFrame(card, fg_color=row_bg, corner_radius=6, height=36)
            row.pack(fill="x", padx=16, pady=2)
            row.pack_propagate(False)

            is_closed = o["status"].lower() == "closed"
            st_text = "Completed" if is_closed else "Pending"
            st_col = SUCCESS if is_closed else WARNING
            st_bg = SUCCESS_BG if is_closed else WARNING_BG

            ctk.CTkLabel(row, text=str(i + 1), font=FONT_SMALL, text_color=TEXT_SEC, width=30, anchor="w").pack(side="left", padx=4)
            ctk.CTkLabel(row, text=f"#{o['id']}", font=FONT_SMALL_BOLD, text_color=PRIMARY, width=80, anchor="w").pack(side="left", padx=4)
            ctk.CTkLabel(row, text=o["customer_name"], font=FONT_SMALL, text_color=TEXT_PRI, width=130, anchor="w").pack(side="left", padx=4)

            st_box = ctk.CTkFrame(row, fg_color="transparent", width=80)
            st_box.pack(side="left", padx=4)
            Badge(st_box, text=st_text, fg_color=st_bg, text_color=st_col).pack(anchor="w")

            ctk.CTkLabel(row, text=f"₹ {o['total']:,.2f}", font=FONT_SMALL_BOLD, text_color=TEXT_PRI, width=80, anchor="w").pack(side="left", padx=4)

        ctk.CTkFrame(card, height=8, fg_color="transparent").pack()

    # ── Quick Actions ──────────────────────────────────────────────────────────
    def _build_quick_actions(self, parent):
        card = Card(parent)
        card.grid(row=0, column=0, sticky="nsew", padx=(0, 8))

        ctk.CTkLabel(card, text="⚡  Quick Actions", font=FONT_H2, text_color=TEXT_PRI).pack(
            anchor="w", padx=16, pady=(16, 12)
        )

        btn_row = ctk.CTkFrame(card, fg_color="transparent")
        btn_row.pack(fill="x", padx=16, pady=(0, 16))
        role = self.user.get("role", "")
        all_actions = [
            ("➕ New Order", PRIMARY, "orders", {"admin", "developer", "owner", "manager", "counter", "waiter"}),
            ("🍽 View Menu", "#0284C7", "menu", {"admin", "developer", "owner", "manager", "waiter"}),
            ("🧾 View Bills", "#7C3AED", "billing_history", {"admin", "developer", "owner", "manager", "counter"}),
            ("👥 Customers", "#D97706", "customers", {"admin", "developer", "owner", "manager"}),
            ("⚙ Settings", "#475569", "settings", {"admin", "developer", "owner", "manager"}),
        ]
        actions = [(label, color, lambda k=key: self._navigate(k))
                   for label, color, key, allowed in all_actions if role in allowed]
        for col in range(max(1, len(actions))):
            btn_row.grid_columnconfigure(col, weight=1)

        for idx, (label, color, cmd) in enumerate(actions):
            ctk.CTkButton(
                btn_row, text=label, font=FONT_SMALL_BOLD, fg_color=BG_CARD_ALT,
                border_color=BORDER, border_width=1, text_color=color, hover_color="#F1F5F9",
                height=42, corner_radius=8, command=cmd
            ).grid(row=0, column=idx, padx=4, sticky="ew")

    # ── System Status ──────────────────────────────────────────────────────────
    def _build_system_status(self, parent, open_bugs):
        card = Card(parent)
        card.grid(row=0, column=1, sticky="nsew", padx=(8, 0))

        ctk.CTkLabel(card, text="🛡  System Status", font=FONT_H2, text_color=TEXT_PRI).pack(
            anchor="w", padx=16, pady=(16, 12)
        )

        grid = ctk.CTkFrame(card, fg_color="transparent")
        grid.pack(fill="x", padx=16, pady=(0, 16))
        grid.grid_columnconfigure((0, 1, 2, 3), weight=1)

        indicators = [
            ("Database", "Connected", "🗄", SUCCESS, SUCCESS_BG),
            ("System", "Running", "✅", SUCCESS, SUCCESS_BG),
            ("Logs", "Active", "📄", SUCCESS, SUCCESS_BG),
            ("Open Bugs", f"{open_bugs} Open", "🐛", DANGER if open_bugs else SUCCESS, DANGER_BG if open_bugs else SUCCESS_BG),
        ]

        for i, (title, status, icon, color, bg) in enumerate(indicators):
            col_box = ctk.CTkFrame(grid, fg_color=bg, corner_radius=8)
            col_box.grid(row=0, column=i, padx=4, sticky="ew")
            ctk.CTkLabel(col_box, text=f"{icon} {title}", font=FONT_TINY, text_color=TEXT_SEC).pack(pady=(6, 2))
            ctk.CTkLabel(col_box, text=status, font=FONT_SMALL_BOLD, text_color=color).pack(pady=(0, 6))

    # ── Navigation Helpers ─────────────────────────────────────────────────────
    def _navigate(self, page_key):
        main_win = self.master.master
        if hasattr(main_win, "_show_page"):
            main_win._show_page(page_key)

    def _go_new_order(self):
        self._navigate("orders")

    def _go_orders(self):
        self._navigate("orders")
