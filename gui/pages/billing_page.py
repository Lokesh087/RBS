# gui/pages/billing_page.py – Modern Billing & Invoice Generator for Spice Garden
import os
import tkinter.messagebox as mb
import customtkinter as ctk

from gui.theme import *
from gui.components import Card, PageHeader, Badge, SearchBar
from modules.billing import calculate_bill, save_bill, format_bill_text, get_bill
from modules.orders import get_all_orders, get_order_items

_pending_order_id = None   # Pre-selected order from OrdersPage


class BillingPage(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color=BG_PAGE)
        self._current_order_id = None
        self._all_orders = []
        self._current_calc = None
        self._payment_method = "Cash"
        self._build()
        self._load_orders()

    def _build(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        # ── 1. Page Header ─────────────────────────────────────────────────────
        self.header = PageHeader(
            self,
            title="🧾  Billing & Invoicing",
            subtitle="Calculate GST-compliant bills, record payments, and generate invoices.",
            breadcrumbs=["Dashboard", "Billing"],
            action_text="Refresh Orders",
            action_icon="⟳",
            action_color=PRIMARY,
            action_cmd=self._load_orders,
        )
        self.header.grid(row=0, column=0, sticky="ew", padx=24, pady=(20, 10))

        # ── 2. Scrollable Body ─────────────────────────────────────────────────
        scroll = ctk.CTkScrollableFrame(self, fg_color="transparent")
        scroll.grid(row=2, column=0, sticky="nsew", padx=24, pady=(0, 20))
        scroll.grid_columnconfigure(0, weight=64)
        scroll.grid_columnconfigure(1, weight=36)

        # Left Column: Select Order (1), Order Details (2), Order Items (3)
        left_col = ctk.CTkFrame(scroll, fg_color="transparent")
        left_col.grid(row=0, column=0, sticky="nsew", padx=(0, 12))

        # Right Column: Bill Summary & Payment (4), Invoice Preview (5)
        right_col = ctk.CTkFrame(scroll, fg_color="transparent")
        right_col.grid(row=0, column=1, sticky="nsew", padx=(12, 0))

        self._build_step1_select_order(left_col)
        self._build_step2_order_details(left_col)
        self._build_step3_order_items(left_col)

        self._build_step4_bill_summary(right_col)
        self._build_step5_invoice_preview(right_col)

    # ── Step 1: Select Order ───────────────────────────────────────────────────
    def _build_step1_select_order(self, parent):
        card = Card(parent)
        card.pack(fill="x", pady=(0, 14))

        th = ctk.CTkFrame(card, fg_color="transparent")
        th.pack(fill="x", padx=16, pady=(16, 8))
        ctk.CTkLabel(th, text="1. Select Order", font=FONT_H2, text_color=TEXT_PRI).pack(side="left")

        # Search bar
        s_box = ctk.CTkFrame(card, fg_color="transparent")
        s_box.pack(fill="x", padx=16, pady=(0, 8))
        self.order_search = SearchBar(s_box, placeholder="Search by order no. or customer name...", width=320, command=lambda _: self._filter_orders())
        self.order_search.pack(side="left", padx=(0, 8))
        ctk.CTkButton(
            s_box, text="Search", font=FONT_SMALL_BOLD, fg_color=PRIMARY, hover_color=PRIMARY_HOVER,
            width=75, height=36, corner_radius=8, command=self._filter_orders
        ).pack(side="left")

        # Table header
        cols = [("Order #", 70), ("Date & Time", 125), ("Customer", 130), ("Amount (₹)", 90), ("Status", 80), ("Action", 60)]
        hr = ctk.CTkFrame(card, fg_color=BG_CARD_ALT, corner_radius=6, height=32)
        hr.pack(fill="x", padx=16, pady=(0, 4))
        for col_name, w in cols:
            ctk.CTkLabel(hr, text=col_name, font=FONT_SMALL_BOLD, text_color=TEXT_SEC, width=w, anchor="w").pack(side="left", padx=4)

        # Orders list
        self.orders_list_frame = ctk.CTkFrame(card, fg_color="transparent")
        self.orders_list_frame.pack(fill="x", padx=16, pady=(0, 12))

    # ── Step 2: Order Details ──────────────────────────────────────────────────
    def _build_step2_order_details(self, parent):
        card = Card(parent)
        card.pack(fill="x", pady=(0, 14))

        ctk.CTkLabel(card, text="2. Order Details", font=FONT_H2, text_color=TEXT_PRI).pack(
            anchor="w", padx=16, pady=(16, 10)
        )

        grid = ctk.CTkFrame(card, fg_color="transparent")
        grid.pack(fill="x", padx=16, pady=(0, 16))
        grid.grid_columnconfigure((0, 1, 2), weight=1)

        # Order No
        b1 = ctk.CTkFrame(grid, fg_color="transparent")
        b1.grid(row=0, column=0, sticky="ew", padx=(0, 6), pady=4)
        ctk.CTkLabel(b1, text="Order No.", font=FONT_SMALL_BOLD, text_color=TEXT_SEC).pack(anchor="w", pady=(0, 2))
        self.order_no_entry = ctk.CTkEntry(b1, font=FONT_BODY, height=36, fg_color=BG_CARD_ALT, border_color=BORDER)
        self.order_no_entry.pack(fill="x")

        # Date & Time
        b2 = ctk.CTkFrame(grid, fg_color="transparent")
        b2.grid(row=0, column=1, sticky="ew", padx=3, pady=4)
        ctk.CTkLabel(b2, text="Date & Time", font=FONT_SMALL_BOLD, text_color=TEXT_SEC).pack(anchor="w", pady=(0, 2))
        self.order_time_entry = ctk.CTkEntry(b2, font=FONT_BODY, height=36, fg_color=BG_CARD_ALT, border_color=BORDER)
        self.order_time_entry.pack(fill="x")

        # Customer
        b3 = ctk.CTkFrame(grid, fg_color="transparent")
        b3.grid(row=0, column=2, sticky="ew", padx=(6, 0), pady=4)
        ctk.CTkLabel(b3, text="Customer", font=FONT_SMALL_BOLD, text_color=TEXT_SEC).pack(anchor="w", pady=(0, 2))
        self.order_cust_entry = ctk.CTkEntry(b3, font=FONT_BODY, height=36, fg_color=BG_CARD_ALT, border_color=BORDER)
        self.order_cust_entry.pack(fill="x")

    # ── Step 3: Order Items Table ──────────────────────────────────────────────
    def _build_step3_order_items(self, parent):
        card = Card(parent)
        card.pack(fill="x", pady=(0, 14))

        th = ctk.CTkFrame(card, fg_color="transparent")
        th.pack(fill="x", padx=16, pady=(16, 8))
        ctk.CTkLabel(th, text="3. Order Items", font=FONT_H2, text_color=TEXT_PRI).pack(side="left")

        # Columns
        cols = [("#", 30), ("Item Name", 220), ("Unit Price (₹)", 100), ("Quantity", 80), ("Total (₹)", 90)]
        hr = ctk.CTkFrame(card, fg_color=BG_CARD_ALT, corner_radius=6, height=32)
        hr.pack(fill="x", padx=16, pady=(0, 4))
        for col_name, w in cols:
            ctk.CTkLabel(hr, text=col_name, font=FONT_SMALL_BOLD, text_color=TEXT_SEC, width=w, anchor="w").pack(side="left", padx=4)

        self.bill_items_frame = ctk.CTkFrame(card, fg_color="transparent")
        self.bill_items_frame.pack(fill="x", padx=16, pady=(0, 16))

    # ── Step 4: Bill Summary & Payment ─────────────────────────────────────────
    def _build_step4_bill_summary(self, parent):
        card = Card(parent)
        card.pack(fill="x", pady=(0, 14))

        ctk.CTkLabel(card, text="4. Bill Summary", font=FONT_H2, text_color=TEXT_PRI).pack(
            anchor="w", padx=16, pady=(16, 12)
        )

        # Subtotal
        r1 = ctk.CTkFrame(card, fg_color="transparent")
        r1.pack(fill="x", padx=16, pady=4)
        ctk.CTkLabel(r1, text="Subtotal", font=FONT_BODY, text_color=TEXT_SEC).pack(side="left")
        self.subtotal_lbl = ctk.CTkLabel(r1, text="₹ 0.00", font=FONT_BODY_BOLD, text_color=TEXT_PRI)
        self.subtotal_lbl.pack(side="right")

        # Tax
        r2 = ctk.CTkFrame(card, fg_color="transparent")
        r2.pack(fill="x", padx=16, pady=4)
        ctk.CTkLabel(r2, text="Tax (GST 5%)", font=FONT_BODY, text_color=TEXT_SEC).pack(side="left")
        self.tax_lbl = ctk.CTkLabel(r2, text="₹ 0.00", font=FONT_BODY, text_color=TEXT_PRI)
        self.tax_lbl.pack(side="right")

        ctk.CTkFrame(card, height=1, fg_color=BORDER).pack(fill="x", padx=16, pady=8)

        # Grand Total
        gt_box = ctk.CTkFrame(card, fg_color=PRIMARY_LIGHT, corner_radius=8)
        gt_box.pack(fill="x", padx=16, pady=(0, 14))
        ctk.CTkLabel(gt_box, text="Grand Total", font=FONT_H2, text_color=PRIMARY).pack(side="left", padx=12, pady=10)
        self.grand_total_lbl = ctk.CTkLabel(gt_box, text="₹ 0.00", font=("Segoe UI", 18, "bold"), text_color=PRIMARY)
        self.grand_total_lbl.pack(side="right", padx=12, pady=10)

        # Payment Method Radios
        ctk.CTkLabel(card, text="Payment Method", font=FONT_SMALL_BOLD, text_color=TEXT_SEC).pack(
            anchor="w", padx=16, pady=(0, 4)
        )

        p_row = ctk.CTkFrame(card, fg_color="transparent")
        p_row.pack(fill="x", padx=16, pady=(0, 12))
        self.pay_var = ctk.StringVar(value="Cash")
        for m in ["Cash", "UPI", "Card", "Other"]:
            ctk.CTkRadioButton(
                p_row, text=m, variable=self.pay_var, value=m, font=FONT_SMALL,
                fg_color=PRIMARY, text_color=TEXT_PRI, border_color=BORDER, height=20
            ).pack(side="left", padx=4)

        # Payment Received & Change
        pc_row = ctk.CTkFrame(card, fg_color="transparent")
        pc_row.pack(fill="x", padx=16, pady=(0, 14))
        pc_row.grid_columnconfigure((0, 1), weight=1)

        b1 = ctk.CTkFrame(pc_row, fg_color="transparent")
        b1.grid(row=0, column=0, sticky="ew", padx=(0, 6))
        ctk.CTkLabel(b1, text="Payment Received (₹)", font=FONT_SMALL_BOLD, text_color=TEXT_SEC).pack(anchor="w", pady=(0, 2))
        self.received_entry = ctk.CTkEntry(b1, font=FONT_BODY, height=36, fg_color=BG_CARD_ALT, border_color=BORDER)
        self.received_entry.pack(fill="x")
        self.received_entry.bind("<KeyRelease>", self._calc_change)

        b2 = ctk.CTkFrame(pc_row, fg_color="transparent")
        b2.grid(row=0, column=1, sticky="ew", padx=(6, 0))
        ctk.CTkLabel(b2, text="Change (₹)", font=FONT_SMALL_BOLD, text_color=TEXT_SEC).pack(anchor="w", pady=(0, 2))
        self.change_entry = ctk.CTkEntry(b2, font=FONT_BODY, height=36, fg_color=BG_CARD_ALT, border_color=BORDER)
        self.change_entry.pack(fill="x")
        self.change_entry.insert(0, "0.00")

        # Action Buttons
        self.gen_btn = ctk.CTkButton(
            card, text="✅ Generate & Save Bill", font=FONT_H3, fg_color=PRIMARY,
            hover_color=PRIMARY_HOVER, height=44, corner_radius=8, command=self._generate_bill
        )
        self.gen_btn.pack(fill="x", padx=16, pady=(0, 8))

        ctk.CTkButton(
            card, text="🖨 Print Preview", font=FONT_BODY, fg_color=BG_CARD,
            border_color=BORDER, border_width=1, text_color=TEXT_PRI, hover_color="#F1F5F9",
            height=36, corner_radius=8, command=self._print_preview
        ).pack(fill="x", padx=16, pady=(0, 16))

        self.status_msg = ctk.CTkLabel(card, text="", font=FONT_SMALL, text_color=SUCCESS)
        self.status_msg.pack(padx=16, pady=(0, 10))

    # ── Step 5: Invoice Preview Card ───────────────────────────────────────────
    def _build_step5_invoice_preview(self, parent):
        card = Card(parent)
        card.pack(fill="x", pady=(0, 14))

        th = ctk.CTkFrame(card, fg_color="transparent")
        th.pack(fill="x", padx=16, pady=(16, 8))
        ctk.CTkLabel(th, text="5. Invoice Preview", font=FONT_H2, text_color=TEXT_PRI).pack(side="left")

        ctk.CTkButton(
            th, text="⟳ Refresh", font=FONT_TINY, fg_color="transparent",
            text_color=PRIMARY, hover_color="#E8F7EE", width=65, height=24,
            command=self._refresh_preview
        ).pack(side="right")

        self.invoice_box = ctk.CTkTextbox(
            card, font=FONT_MONO, fg_color="#F8FAFC", text_color=TEXT_PRI,
            border_width=1, border_color=BORDER, corner_radius=8, height=360, wrap="none"
        )
        self.invoice_box.pack(fill="both", expand=True, padx=16, pady=(0, 16))
        self.invoice_box.insert("1.0", "\n\n   Select an order to generate invoice...")
        self.invoice_box.configure(state="disabled")

    # ── Operations ─────────────────────────────────────────────────────────────
    def _load_orders(self):
        orders = get_all_orders()
        self._all_orders = orders
        self._render_orders(orders)

    def _render_orders(self, orders):
        for w in self.orders_list_frame.winfo_children():
            w.destroy()

        if not orders:
            ctk.CTkLabel(self.orders_list_frame, text="No open orders available.", font=FONT_SMALL, text_color=TEXT_SEC).pack(pady=10)
            return

        for idx, o in enumerate(orders[:6]):
            row_bg = BG_CARD if idx % 2 == 0 else BG_CARD_ALT
            row = ctk.CTkFrame(self.orders_list_frame, fg_color=row_bg, corner_radius=6, height=36)
            row.pack(fill="x", pady=2)
            row.pack_propagate(False)

            is_open = o["status"] == "open"
            st_text = "Pending" if is_open else "Billed"
            st_col = WARNING if is_open else SUCCESS
            st_bg = WARNING_BG if is_open else SUCCESS_BG

            ctk.CTkLabel(row, text=f"#{o['id']}", font=FONT_SMALL_BOLD, text_color=PRIMARY, width=70, anchor="w").pack(side="left", padx=4)
            ctk.CTkLabel(row, text=o["created_at"][:16], font=FONT_TINY, text_color=TEXT_SEC, width=125, anchor="w").pack(side="left", padx=4)
            ctk.CTkLabel(row, text=o["customer_name"], font=FONT_SMALL, text_color=TEXT_PRI, width=130, anchor="w").pack(side="left", padx=4)
            ctk.CTkLabel(row, text=f"₹ {o['total']:,.2f}", font=FONT_SMALL_BOLD, text_color=TEXT_PRI, width=90, anchor="w").pack(side="left", padx=4)

            st_frame = ctk.CTkFrame(row, fg_color="transparent", width=80)
            st_frame.pack(side="left", padx=4)
            Badge(st_frame, text=st_text, fg_color=st_bg, text_color=st_col).pack(anchor="w")

            btn = ctk.CTkButton(
                row, text="Load", font=FONT_TINY, fg_color=PRIMARY_LIGHT, text_color=PRIMARY,
                hover_color="#CBEEDB", width=50, height=26, corner_radius=6,
                command=lambda od=o: self._select_order(od["id"])
            )
            btn.pack(side="left", padx=4)

            row.bind("<Button-1>", lambda e, od=o: self._select_order(od["id"]))

    def _select_order(self, order_id: int):
        self._current_order_id = order_id
        self.order_no_entry.delete(0, "end"); self.order_no_entry.insert(0, f"ORD-{order_id:04d}")

        # Check existing bill or calculate preview
        existing = get_bill(order_id)
        if existing:
            self._current_calc = existing
            self._render_bill_data(existing)
            self.status_msg.configure(text="✅ Order is already billed.", text_color=SUCCESS)
        else:
            ok, result = calculate_bill(order_id)
            if ok:
                self._current_calc = result
                self._render_bill_data(result)
                self.status_msg.configure(text="Ready to generate bill.", text_color=TEXT_SEC)
            else:
                self.status_msg.configure(text=str(result), text_color=DANGER)

    def _render_bill_data(self, bill_dict):
        # Update details
        import datetime
        self.order_time_entry.delete(0, "end")
        self.order_time_entry.insert(0, datetime.datetime.now().strftime("%Y-%m-%d %H:%M"))

        # Render items
        for w in self.bill_items_frame.winfo_children():
            w.destroy()

        items = bill_dict.get("items", [])
        for idx, it in enumerate(items):
            row_bg = BG_CARD if idx % 2 == 0 else BG_CARD_ALT
            row = ctk.CTkFrame(self.bill_items_frame, fg_color=row_bg, corner_radius=6, height=34)
            row.pack(fill="x", pady=2)
            row.pack_propagate(False)

            ctk.CTkLabel(row, text=str(idx + 1), font=FONT_SMALL, text_color=TEXT_SEC, width=30, anchor="w").pack(side="left", padx=4)
            ctk.CTkLabel(row, text=it["name"], font=FONT_SMALL_BOLD, text_color=TEXT_PRI, width=220, anchor="w").pack(side="left", padx=4)
            ctk.CTkLabel(row, text=f"₹ {it['unit_price']:.2f}", font=FONT_SMALL, text_color=TEXT_PRI, width=100, anchor="w").pack(side="left", padx=4)
            ctk.CTkLabel(row, text=str(it["quantity"]), font=FONT_SMALL_BOLD, text_color=TEXT_PRI, width=80, anchor="w").pack(side="left", padx=4)
            ctk.CTkLabel(row, text=f"₹ {it['line_total']:.2f}", font=FONT_SMALL_BOLD, text_color=PRIMARY, width=90, anchor="w").pack(side="left", padx=4)

        # Update summary
        subtotal = bill_dict["subtotal"]
        tax = bill_dict["gst_amount"]
        total = bill_dict["total"]

        self.subtotal_lbl.configure(text=f"₹ {subtotal:,.2f}")
        self.tax_lbl.configure(text=f"₹ {tax:,.2f}")
        self.grand_total_lbl.configure(text=f"₹ {total:,.2f}")
        self.received_entry.delete(0, "end")
        self.received_entry.insert(0, f"{total:.2f}")
        self._calc_change()

        # Update formatted text
        text = format_bill_text(bill_dict, restaurant_name="SPICE GARDEN RESTAURANT")
        self.invoice_box.configure(state="normal")
        self.invoice_box.delete("1.0", "end")
        self.invoice_box.insert("1.0", text)
        self.invoice_box.configure(state="disabled")

    def _calc_change(self, event=None):
        if not self._current_calc:
            return
        try:
            rec = float(self.received_entry.get().strip() or "0")
            tot = float(self._current_calc.get("total", 0))
            change = max(0.0, round(rec - tot, 2))
            self.change_entry.delete(0, "end")
            self.change_entry.insert(0, f"{change:.2f}")
        except Exception:
            pass

    def _generate_bill(self):
        if not self._current_order_id:
            mb.showwarning("Billing", "Select an order to generate bill.")
            return

        ok, msg = save_bill(self._current_order_id)
        if ok:
            mb.showinfo("Invoice Generated", f"Invoice successfully created and saved for Order #{self._current_order_id}!")
            self.status_msg.configure(text="✅ Bill saved successfully.", text_color=SUCCESS)
            self._load_orders()
            self._select_order(self._current_order_id)
        else:
            mb.showerror("Error", msg)
            self.status_msg.configure(text=msg, text_color=DANGER)

    def _print_preview(self):
        if not self._current_calc:
            mb.showwarning("Print", "No bill loaded to print.")
            return
        mb.showinfo("Print Bill", f"Sent receipt for Order #{self._current_order_id} to system printer.")

    def _filter_orders(self):
        q = self.order_search.get().strip().lower()
        if not q:
            self._render_orders(self._all_orders)
            return
        filtered = [
            o for o in self._all_orders
            if q in str(o["id"]) or q in o["customer_name"].lower()
        ]
        self._render_orders(filtered)

    def _refresh_preview(self):
        if self._current_order_id:
            self._select_order(self._current_order_id)

    def _load_pending(self):
        global _pending_order_id
        if _pending_order_id:
            self._select_order(_pending_order_id)
            _pending_order_id = None
