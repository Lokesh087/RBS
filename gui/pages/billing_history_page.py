# gui/pages/billing_history_page.py – Billing History & Invoices
import customtkinter as ctk
from gui.theme import *
from gui.components import Card, PageHeader, StatCard, Badge, SearchBar
from database.db import get_connection
from modules.billing import format_bill_text
from quality.error_logger import log_error


class BillingHistoryPage(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color=BG_PAGE)
        self._all_bills = []
        self._selected_bill = None
        self._build()
        self._load_bills()

    def _build(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        # Header
        self.header = PageHeader(
            self,
            title="🧾  Billing History",
            subtitle="Search, inspect, and reprint past invoices.",
            breadcrumbs=["Dashboard", "Billing History"],
            action_text="Refresh",
            action_icon="⟳",
            action_color=PRIMARY,
            action_cmd=self._load_bills,
        )
        self.header.grid(row=0, column=0, sticky="ew", padx=24, pady=(20, 10))

        # Stat cards row
        self.stats_row = ctk.CTkFrame(self, fg_color="transparent")
        self.stats_row.grid(row=1, column=0, sticky="ew", padx=24, pady=(0, 12))
        self.stats_row.grid_columnconfigure((0, 1, 2, 3), weight=1)

        # Main Content: Left table (65%), Right preview (35%)
        content = ctk.CTkFrame(self, fg_color="transparent")
        content.grid(row=2, column=0, sticky="nsew", padx=24, pady=(0, 20))
        content.grid_columnconfigure(0, weight=65)
        content.grid_columnconfigure(1, weight=35)
        content.grid_rowconfigure(0, weight=1)

        # Left: Invoices Table Card
        table_card = Card(content)
        table_card.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        table_card.grid_rowconfigure(2, weight=1)
        table_card.grid_columnconfigure(0, weight=1)

        # Filter bar
        filter_box = ctk.CTkFrame(table_card, fg_color="transparent")
        filter_box.grid(row=0, column=0, sticky="ew", padx=16, pady=12)

        self.search_bar = SearchBar(filter_box, placeholder="Search by Invoice # or Customer...", width=260)
        self.search_bar.pack(side="left", padx=(0, 10))

        ctk.CTkButton(
            filter_box, text="Filter", font=FONT_H3, fg_color=PRIMARY, hover_color=PRIMARY_HOVER,
            width=80, height=36, corner_radius=8, command=self._apply_filter
        ).pack(side="left", padx=4)

        ctk.CTkButton(
            filter_box, text="Reset", font=FONT_BODY, fg_color=BG_CARD, border_color=BORDER, border_width=1,
            text_color=TEXT_PRI, hover_color="#F1F5F9", width=70, height=36, corner_radius=8,
            command=self._reset_filter
        ).pack(side="left", padx=4)

        # Table header row
        cols = [("#", 40), ("Invoice No.", 100), ("Order", 60), ("Customer", 130), ("Date & Time", 120), ("Amount (₹)", 90), ("Status", 80), ("Action", 60)]
        th = ctk.CTkFrame(table_card, fg_color=BG_CARD_ALT, corner_radius=6, height=36)
        th.grid(row=1, column=0, sticky="ew", padx=14, pady=(0, 4))
        for col_name, col_w in cols:
            ctk.CTkLabel(th, text=col_name, font=FONT_SMALL_BOLD, text_color=TEXT_SEC, width=col_w, anchor="w").pack(side="left", padx=6, pady=6)

        # Table rows scroll area
        self.table_scroll = ctk.CTkScrollableFrame(table_card, fg_color="transparent")
        self.table_scroll.grid(row=2, column=0, sticky="nsew", padx=10, pady=(0, 10))

        # Right: Invoice Preview Card
        self.preview_card = Card(content)
        self.preview_card.grid(row=0, column=1, sticky="nsew", padx=(10, 0))
        self.preview_card.grid_rowconfigure(1, weight=1)
        self.preview_card.grid_columnconfigure(0, weight=1)

        p_header = ctk.CTkFrame(self.preview_card, fg_color="transparent")
        p_header.grid(row=0, column=0, sticky="ew", padx=16, pady=12)
        ctk.CTkLabel(p_header, text="🧾  Invoice Preview", font=FONT_H2, text_color=TEXT_PRI).pack(side="left")

        self.preview_box = ctk.CTkTextbox(
            self.preview_card, font=FONT_MONO, fg_color="#F8FAFC", text_color=TEXT_PRI,
            border_width=1, border_color=BORDER, corner_radius=8, wrap="none"
        )
        self.preview_box.grid(row=1, column=0, sticky="nsew", padx=16, pady=(0, 12))
        self.preview_box.insert("end", "\n\n      Select an invoice to preview receipt...")
        self.preview_box.configure(state="disabled")

        p_footer = ctk.CTkFrame(self.preview_card, fg_color="transparent")
        p_footer.grid(row=2, column=0, sticky="ew", padx=16, pady=(0, 16))
        ctk.CTkButton(
            p_footer, text="🖨 Print Invoice", font=FONT_H3, fg_color=PRIMARY,
            hover_color=PRIMARY_HOVER, height=38, corner_radius=8, command=self._print_selected
        ).pack(fill="x")

    def _load_bills(self):
        try:
            conn = get_connection()
            query = """
                SELECT b.id, b.order_id, b.subtotal, b.gst_rate, b.gst_amount, b.total, b.created_at,
                       COALESCE(c.name, 'Walk-in') AS customer_name
                FROM bills b
                LEFT JOIN orders o ON o.id = b.order_id
                LEFT JOIN customers c ON c.id = o.customer_id
                ORDER BY b.created_at DESC
            """
            rows = conn.execute(query).fetchall()
            conn.close()
            self._all_bills = [dict(r) for r in rows]
        except Exception as e:
            log_error("BillingHistory", "Failed to fetch bills", str(e))
            self._all_bills = []

        self._render_stats()
        self._render_table(self._all_bills)

    def _render_stats(self):
        for w in self.stats_row.winfo_children():
            w.destroy()

        total_cnt = len(self._all_bills)
        total_rev = sum(b["total"] for b in self._all_bills)
        avg_val = (total_rev / total_cnt) if total_cnt else 0

        # Today's count
        import datetime
        today_str = datetime.date.today().isoformat()
        today_cnt = sum(1 for b in self._all_bills if str(b["created_at"]).startswith(today_str))

        cards = [
            ("Total Invoices", str(total_cnt), "🧾", "+100% recorded", PRIMARY, PRIMARY_LIGHT),
            ("Total Revenue", f"₹ {total_rev:,.2f}", "💰", "All time sales", SUCCESS, SUCCESS_BG),
            ("Avg Invoice", f"₹ {avg_val:,.2f}", "📊", "Per bill average", INFO, INFO_BG),
            ("Today's Bills", str(today_cnt), "📅", "Generated today", WARNING, WARNING_BG),
        ]

        for i, (title, val, icon, trend, col, bg) in enumerate(cards):
            card = StatCard(self.stats_row, title=title, value=val, icon=icon, trend_text=trend,
                            trend_color=col, accent_color=col, icon_bg=bg)
            card.grid(row=0, column=i, padx=6, sticky="ew")

    def _render_table(self, bills):
        for w in self.table_scroll.winfo_children():
            w.destroy()

        if not bills:
            empty = ctk.CTkLabel(self.table_scroll, text="No invoices found matching criteria.", font=FONT_BODY, text_color=TEXT_SEC)
            empty.pack(pady=40)
            return

        for idx, bill in enumerate(bills):
            row_bg = BG_CARD if idx % 2 == 0 else BG_CARD_ALT
            row = ctk.CTkFrame(self.table_scroll, fg_color=row_bg, corner_radius=6, height=40)
            row.pack(fill="x", pady=2)
            row.pack_propagate(False)

            inv_no = f"INV-{bill['id']:04d}"
            date_display = bill["created_at"][:16] if bill.get("created_at") else "—"

            ctk.CTkLabel(row, text=str(idx + 1), font=FONT_SMALL, text_color=TEXT_SEC, width=40, anchor="w").pack(side="left", padx=6)
            ctk.CTkLabel(row, text=inv_no, font=FONT_SMALL_BOLD, text_color=PRIMARY, width=100, anchor="w").pack(side="left", padx=6)
            ctk.CTkLabel(row, text=f"#{bill['order_id']}", font=FONT_SMALL, text_color=TEXT_PRI, width=60, anchor="w").pack(side="left", padx=6)
            ctk.CTkLabel(row, text=bill["customer_name"], font=FONT_SMALL, text_color=TEXT_PRI, width=130, anchor="w").pack(side="left", padx=6)
            ctk.CTkLabel(row, text=date_display, font=FONT_TINY, text_color=TEXT_SEC, width=120, anchor="w").pack(side="left", padx=6)
            ctk.CTkLabel(row, text=f"₹ {bill['total']:,.2f}", font=FONT_SMALL_BOLD, text_color=TEXT_PRI, width=90, anchor="w").pack(side="left", padx=6)

            badge_frame = ctk.CTkFrame(row, fg_color="transparent", width=80)
            badge_frame.pack(side="left", padx=6)
            Badge(badge_frame, text="Paid", fg_color=SUCCESS_BG, text_color=SUCCESS).pack(anchor="w")

            btn = ctk.CTkButton(
                row, text="View", width=55, height=26, font=FONT_TINY,
                fg_color=PRIMARY_LIGHT, text_color=PRIMARY, hover_color="#CBEEDB", corner_radius=6,
                command=lambda b=bill: self._select_bill(b)
            )
            btn.pack(side="left", padx=6)

            # Click row to select
            row.bind("<Button-1>", lambda e, b=bill: self._select_bill(b))
            for ch in row.winfo_children():
                if ch != btn:
                    ch.bind("<Button-1>", lambda e, b=bill: self._select_bill(b))

    def _select_bill(self, bill):
        self._selected_bill = bill
        # Fetch items
        from modules.orders import get_order_items
        items = get_order_items(bill["order_id"])
        full_bill = dict(bill)
        full_bill["items"] = items
        text = format_bill_text(full_bill, restaurant_name="SPICE GARDEN RESTAURANT")

        self.preview_box.configure(state="normal")
        self.preview_box.delete("1.0", "end")
        self.preview_box.insert("1.0", text)
        self.preview_box.configure(state="disabled")

    def _apply_filter(self):
        query = self.search_bar.get().strip().lower()
        if not query:
            self._render_table(self._all_bills)
            return

        filtered = [
            b for b in self._all_bills
            if query in f"inv-{b['id']:04d}".lower()
            or query in str(b["order_id"])
            or query in b["customer_name"].lower()
        ]
        self._render_table(filtered)

    def _reset_filter(self):
        self.search_bar.set("")
        self._render_table(self._all_bills)

    def _print_selected(self):
        if not self._selected_bill:
            return
        # Simulated print action with feedback
        import tkinter.messagebox as mb
        mb.showinfo("Print Invoice", f"Sent INV-{self._selected_bill['id']:04d} to system printer.")
