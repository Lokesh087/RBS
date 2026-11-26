# gui/pages/orders_page.py – Modern Order Management for Spice Garden
import os
import tkinter.messagebox as mb
import customtkinter as ctk
from PIL import Image

from gui.theme import *
from gui.components import Card, PageHeader, Badge, SearchBar
from modules.orders import (
    create_order, add_order_item, remove_order_item,
    get_order_items, get_all_orders, delete_order,
)
from modules.menu import get_all_menu_items
from modules.customers import get_all_customers

DISH_ASSETS = {
    "paneer": "paneer_butter_masala.png",
    "biryani": "veg_biryani.png",
    "rice": "veg_biryani.png",
    "dosa": "masala_dosa.png",
    "pasta": "pasta.png",
    "dal": "pasta.png",
    "coffee": "cold_coffee.png",
    "drink": "cold_coffee.png",
    "lassi": "cold_coffee.png",
    "burger": "french_fries.png",
    "fries": "french_fries.png",
    "sandwich": "french_fries.png",
}


class OrdersPage(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color=BG_PAGE)
        self._current_order_id = None
        self._order_type = "Dine-in"
        self._all_menu_items = []
        self._all_customers = []
        self._img_cache = {}
        self._order_items_cache = []
        self._discount_pct = 0.0

        self._build()
        self._load_menu_items()
        self._load_customers()
        self._load_recent_orders()

    def _build(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        # ── 1. Page Header ─────────────────────────────────────────────────────
        self.header = PageHeader(
            self,
            title="📋  Order Management",
            subtitle="Create and manage customer orders, add menu items, and send to billing.",
            breadcrumbs=["Dashboard", "Order Management"],
            action_text="New Order",
            action_icon="➕",
            action_color=PRIMARY,
            action_cmd=self._new_order,
        )
        self.header.grid(row=0, column=0, sticky="ew", padx=24, pady=(20, 10))

        # ── 2. Scrollable Order Workflow Area ──────────────────────────────────
        scroll = ctk.CTkScrollableFrame(self, fg_color="transparent")
        scroll.grid(row=2, column=0, sticky="nsew", padx=24, pady=(0, 20))
        scroll.grid_columnconfigure(0, weight=68)
        scroll.grid_columnconfigure(1, weight=32)

        # Left Column: Step 1 (Order Details), Step 2 (Menu Catalog), Step 3 (Order Items Table)
        left_col = ctk.CTkFrame(scroll, fg_color="transparent")
        left_col.grid(row=0, column=0, sticky="nsew", padx=(0, 12))

        # Right Column: Step 4 (Order Summary), Step 5 (Notes & Actions), Step 6 (Recent Orders)
        right_col = ctk.CTkFrame(scroll, fg_color="transparent")
        right_col.grid(row=0, column=1, sticky="nsew", padx=(12, 0))

        self._build_step1_order_details(left_col)
        self._build_step2_menu_catalog(left_col)
        self._build_step3_order_items(left_col)

        self._build_step4_summary_and_actions(right_col)
        self._build_step5_recent_orders(right_col)

    # ── Step 1: Order Details ──────────────────────────────────────────────────
    def _build_step1_order_details(self, parent):
        card = Card(parent)
        card.pack(fill="x", pady=(0, 14))

        ctk.CTkLabel(card, text="1. Order Details", font=FONT_H2, text_color=TEXT_PRI).pack(
            anchor="w", padx=16, pady=(16, 10)
        )

        # Order Type Selector (Dine-in, Takeaway, Home Delivery)
        ctk.CTkLabel(card, text="Order Type *", font=FONT_SMALL_BOLD, text_color=TEXT_SEC).pack(
            anchor="w", padx=16, pady=(0, 4)
        )

        type_row = ctk.CTkFrame(card, fg_color="transparent")
        type_row.pack(fill="x", padx=16, pady=(0, 12))
        type_row.grid_columnconfigure((0, 1, 2), weight=1)

        self._type_buttons = {}
        types = [("🍽  Dine-in", "Dine-in"), ("🛍  Takeaway", "Takeaway"), ("🚲  Home Delivery", "Home Delivery")]
        for idx, (label, val) in enumerate(types):
            is_active = (val == self._order_type)
            btn = ctk.CTkButton(
                type_row, text=label, font=FONT_SMALL_BOLD, height=40, corner_radius=8,
                fg_color=PRIMARY if is_active else BG_CARD_ALT,
                text_color="white" if is_active else TEXT_PRI,
                border_color=BORDER, border_width=1,
                command=lambda v=val: self._select_order_type(v)
            )
            btn.grid(row=0, column=idx, padx=4, sticky="ew")
            self._type_buttons[val] = btn

        # Table number and Customer selector row
        sel_row = ctk.CTkFrame(card, fg_color="transparent")
        sel_row.pack(fill="x", padx=16, pady=(0, 16))
        sel_row.grid_columnconfigure((0, 1), weight=1)

        # Table Number
        t_box = ctk.CTkFrame(sel_row, fg_color="transparent")
        t_box.grid(row=0, column=0, sticky="ew", padx=(0, 6))
        ctk.CTkLabel(t_box, text="Table Number", font=FONT_SMALL_BOLD, text_color=TEXT_SEC).pack(anchor="w", pady=(0, 2))
        self.table_var = ctk.StringVar(value="Table 1")
        self.table_menu = ctk.CTkOptionMenu(
            t_box, values=[f"Table {i}" for i in range(1, 15)], variable=self.table_var,
            font=FONT_BODY, height=36, fg_color=BG_CARD_ALT, text_color=TEXT_PRI, button_color=BORDER
        )
        self.table_menu.pack(fill="x")

        # Customer Selector
        c_box = ctk.CTkFrame(sel_row, fg_color="transparent")
        c_box.grid(row=0, column=1, sticky="ew", padx=(6, 0))
        ctk.CTkLabel(c_box, text="Customer (Optional)", font=FONT_SMALL_BOLD, text_color=TEXT_SEC).pack(anchor="w", pady=(0, 2))

        c_inner = ctk.CTkFrame(c_box, fg_color="transparent")
        c_inner.pack(fill="x")
        self.cust_var = ctk.StringVar(value="Walk-in Customer")
        self.cust_menu = ctk.CTkOptionMenu(
            c_inner, values=["Walk-in Customer"], variable=self.cust_var,
            font=FONT_BODY, height=36, fg_color=BG_CARD_ALT, text_color=TEXT_PRI, button_color=BORDER
        )
        self.cust_menu.pack(side="left", fill="x", expand=True, padx=(0, 4))

    def _select_order_type(self, val):
        self._order_type = val
        for k, btn in self._type_buttons.items():
            if k == val:
                btn.configure(fg_color=PRIMARY, text_color="white")
            else:
                btn.configure(fg_color=BG_CARD_ALT, text_color=TEXT_PRI)

    # ── Step 2: Menu Items Catalog ─────────────────────────────────────────────
    def _build_step2_menu_catalog(self, parent):
        card = Card(parent)
        card.pack(fill="x", pady=(0, 14))

        th = ctk.CTkFrame(card, fg_color="transparent")
        th.pack(fill="x", padx=16, pady=(16, 8))
        ctk.CTkLabel(th, text="2. Menu Items", font=FONT_H2, text_color=TEXT_PRI).pack(side="left")

        # Filter row
        f_row = ctk.CTkFrame(card, fg_color="transparent")
        f_row.pack(fill="x", padx=16, pady=(0, 10))

        self.menu_search = SearchBar(f_row, placeholder="Search menu items...", width=200, command=lambda _: self._filter_menu_catalog())
        self.menu_search.pack(side="left", padx=(0, 8))

        self.menu_cat_var = ctk.StringVar(value="All Categories")
        self.menu_cat_menu = ctk.CTkOptionMenu(
            f_row, values=["All Categories"], variable=self.menu_cat_var,
            font=FONT_BODY, height=36, fg_color=BG_CARD_ALT, text_color=TEXT_PRI, button_color=BORDER,
            command=lambda _: self._filter_menu_catalog()
        )
        self.menu_cat_menu.pack(side="left", padx=(0, 8))

        # Catalog Grid container (2 rows of 3 columns = 6 cards)
        self.catalog_grid = ctk.CTkFrame(card, fg_color="transparent")
        self.catalog_grid.pack(fill="x", padx=16, pady=(0, 16))
        self.catalog_grid.grid_columnconfigure((0, 1, 2), weight=1)

    def _load_menu_items(self):
        self._all_menu_items = get_all_menu_items(available_only=True)
        # Update categories
        cats = sorted(list(set(i["category"] for i in self._all_menu_items)))
        self.menu_cat_menu.configure(values=["All Categories"] + cats)
        self._render_menu_catalog(self._all_menu_items)

    def _render_menu_catalog(self, items):
        for w in self.catalog_grid.winfo_children():
            w.destroy()

        display_items = items[:6]  # Show up to 6 prominent items in quick-add grid
        for idx, item in enumerate(display_items):
            r = idx // 3
            c = idx % 3

            dish_card = ctk.CTkFrame(self.catalog_grid, fg_color=BG_CARD_ALT, border_color=BORDER, border_width=1, corner_radius=10)
            dish_card.grid(row=r, column=c, padx=6, pady=6, sticky="nsew")

            # Image thumbnail
            photo = self._get_dish_image(item["name"])
            if photo:
                ctk.CTkLabel(dish_card, text="", image=photo).pack(pady=(10, 4))
            else:
                ctk.CTkLabel(dish_card, text="🍲", font=("Segoe UI", 26)).pack(pady=(10, 4))

            ctk.CTkLabel(dish_card, text=item["name"], font=FONT_SMALL_BOLD, text_color=TEXT_PRI).pack()
            ctk.CTkLabel(dish_card, text=f"₹ {item['price']:.2f}", font=FONT_SMALL_BOLD, text_color=PRIMARY).pack(pady=(1, 2))
            ctk.CTkLabel(dish_card, text=item["category"], font=FONT_TINY, text_color=TEXT_SEC).pack(pady=(0, 6))

            ctk.CTkButton(
                dish_card, text="+ Add", font=FONT_TINY, fg_color=PRIMARY_LIGHT,
                text_color=PRIMARY, hover_color="#CBEEDB", height=28, corner_radius=6,
                command=lambda it=item: self._add_item_to_order(it)
            ).pack(fill="x", padx=12, pady=(0, 10))

    def _filter_menu_catalog(self):
        query = self.menu_search.get().strip().lower()
        cat = self.menu_cat_var.get()

        res = self._all_menu_items
        if cat != "All Categories":
            res = [i for i in res if i["category"] == cat]
        if query:
            res = [i for i in res if query in i["name"].lower() or query in i["category"].lower()]
        self._render_menu_catalog(res)

    def _get_dish_image(self, item_name):
        lower = item_name.lower()
        matched = "paneer_butter_masala.png"
        for kw, filename in DISH_ASSETS.items():
            if kw in lower:
                matched = filename
                break

        if matched not in self._img_cache:
            p = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "assets", "dishes", matched)
            if os.path.exists(p):
                try:
                    pil = Image.open(p).resize((90, 50))
                    self._img_cache[matched] = ctk.CTkImage(light_image=pil, dark_image=pil, size=(90, 50))
                except Exception:
                    self._img_cache[matched] = None
            else:
                self._img_cache[matched] = None
        return self._img_cache.get(matched)

    # ── Step 3: Order Items Table ──────────────────────────────────────────────
    def _build_step3_order_items(self, parent):
        card = Card(parent)
        card.pack(fill="x", pady=(0, 14))

        th = ctk.CTkFrame(card, fg_color="transparent")
        th.pack(fill="x", padx=16, pady=(16, 8))
        self.order_num_lbl = ctk.CTkLabel(th, text="3. Order Items", font=FONT_H2, text_color=TEXT_PRI)
        self.order_num_lbl.pack(side="left")

        # Table header
        cols = [("#", 30), ("Item Name", 190), ("Price (₹)", 85), ("Quantity", 110), ("Total (₹)", 90), ("Action", 50)]
        hr = ctk.CTkFrame(card, fg_color=BG_CARD_ALT, corner_radius=6, height=32)
        hr.pack(fill="x", padx=16, pady=(0, 4))
        for col_name, w in cols:
            ctk.CTkLabel(hr, text=col_name, font=FONT_SMALL_BOLD, text_color=TEXT_SEC, width=w, anchor="w").pack(side="left", padx=4)

        # Rows container
        self.items_table_frame = ctk.CTkFrame(card, fg_color="transparent")
        self.items_table_frame.pack(fill="x", padx=16, pady=(0, 8))

        # Footer row with Clear Order button and counts
        f_row = ctk.CTkFrame(card, fg_color="transparent")
        f_row.pack(fill="x", padx=16, pady=(8, 16))

        ctk.CTkButton(
            f_row, text="🗑 Clear Order", font=FONT_SMALL, fg_color=DANGER_BG,
            text_color=DANGER, hover_color="#FCA5A5", height=32, corner_radius=6,
            command=self._clear_order
        ).pack(side="left")

        self.totals_label = ctk.CTkLabel(
            f_row, text="Total Items: 0   |   Total: ₹ 0.00", font=FONT_SMALL_BOLD, text_color=TEXT_PRI
        )
        self.totals_label.pack(side="right")

    # ── Step 4: Summary & Actions ──────────────────────────────────────────────
    def _build_step4_summary_and_actions(self, parent):
        card = Card(parent)
        card.pack(fill="x", pady=(0, 14))

        ctk.CTkLabel(card, text="4. Order Summary", font=FONT_H2, text_color=TEXT_PRI).pack(
            anchor="w", padx=16, pady=(16, 12)
        )

        # Subtotal row
        r1 = ctk.CTkFrame(card, fg_color="transparent")
        r1.pack(fill="x", padx=16, pady=4)
        self.subtotal_lbl_title = ctk.CTkLabel(r1, text="Subtotal (0 items)", font=FONT_BODY, text_color=TEXT_SEC)
        self.subtotal_lbl_title.pack(side="left")
        self.subtotal_val_lbl = ctk.CTkLabel(r1, text="₹ 0.00", font=FONT_BODY_BOLD, text_color=TEXT_PRI)
        self.subtotal_val_lbl.pack(side="right")

        # Discount row
        r2 = ctk.CTkFrame(card, fg_color="transparent")
        r2.pack(fill="x", padx=16, pady=4)
        ctk.CTkLabel(r2, text="Discount", font=FONT_BODY, text_color=TEXT_SEC).pack(side="left")

        self.disc_var = ctk.StringVar(value="0%")
        self.disc_menu = ctk.CTkOptionMenu(
            r2, values=["0%", "5%", "10%", "15%", "20%"], variable=self.disc_var,
            width=80, height=28, font=FONT_SMALL, fg_color=BG_CARD_ALT, text_color=TEXT_PRI, button_color=BORDER,
            command=self._on_discount_change
        )
        self.disc_menu.pack(side="right")

        # Tax (5%) row
        r3 = ctk.CTkFrame(card, fg_color="transparent")
        r3.pack(fill="x", padx=16, pady=4)
        ctk.CTkLabel(r3, text="Tax (GST 5%)", font=FONT_BODY, text_color=TEXT_SEC).pack(side="left")
        self.tax_val_lbl = ctk.CTkLabel(r3, text="₹ 0.00", font=FONT_BODY, text_color=TEXT_PRI)
        self.tax_val_lbl.pack(side="right")

        ctk.CTkFrame(card, height=1, fg_color=BORDER).pack(fill="x", padx=16, pady=10)

        # Grand Total Box
        gt_box = ctk.CTkFrame(card, fg_color=PRIMARY_LIGHT, corner_radius=8)
        gt_box.pack(fill="x", padx=16, pady=(0, 16))
        ctk.CTkLabel(gt_box, text="Grand Total", font=FONT_H2, text_color=PRIMARY).pack(side="left", padx=12, pady=10)
        self.grand_total_lbl = ctk.CTkLabel(gt_box, text="₹ 0.00", font=("Segoe UI", 18, "bold"), text_color=PRIMARY)
        self.grand_total_lbl.pack(side="right", padx=12, pady=10)

        # Action Buttons
        act_card = Card(parent)
        act_card.pack(fill="x", pady=(0, 14))
        ctk.CTkLabel(act_card, text="5. Actions", font=FONT_H2, text_color=TEXT_PRI).pack(
            anchor="w", padx=16, pady=(16, 12)
        )

        ctk.CTkButton(
            act_card, text="🧾 Proceed to Billing", font=FONT_H3, fg_color=PRIMARY,
            hover_color=PRIMARY_HOVER, height=42, corner_radius=8, command=self._proceed_to_billing
        ).pack(fill="x", padx=16, pady=(0, 8))

        ctk.CTkButton(
            act_card, text="💾 Save Order", font=FONT_BODY_BOLD, fg_color=BG_CARD,
            border_color=BORDER, border_width=1, text_color=TEXT_PRI, hover_color="#F1F5F9",
            height=38, corner_radius=8, command=self._save_order
        ).pack(fill="x", padx=16, pady=(0, 16))

    # ── Step 5: Recent Orders Strip ────────────────────────────────────────────
    def _build_step5_recent_orders(self, parent):
        card = Card(parent)
        card.pack(fill="x", pady=(0, 14))

        th = ctk.CTkFrame(card, fg_color="transparent")
        th.pack(fill="x", padx=16, pady=(16, 8))
        ctk.CTkLabel(th, text="🕒 Recent Orders (Today)", font=FONT_H3, text_color=TEXT_PRI).pack(side="left")

        self.recent_orders_frame = ctk.CTkFrame(card, fg_color="transparent")
        self.recent_orders_frame.pack(fill="x", padx=16, pady=(0, 16))

    def _load_recent_orders(self):
        for w in self.recent_orders_frame.winfo_children():
            w.destroy()

        orders = get_all_orders()[:4]
        for o in orders:
            row = ctk.CTkFrame(self.recent_orders_frame, fg_color=BG_CARD_ALT, corner_radius=6, height=36)
            row.pack(fill="x", pady=2)
            row.pack_propagate(False)

            is_closed = o["status"].lower() == "closed"
            ctk.CTkLabel(row, text=f"#{o['id']}", font=FONT_SMALL_BOLD, text_color=PRIMARY).pack(side="left", padx=8)
            ctk.CTkLabel(row, text=o["customer_name"], font=FONT_SMALL, text_color=TEXT_PRI).pack(side="left", padx=4)
            ctk.CTkLabel(row, text=f"₹{o['total']:.2f}", font=FONT_SMALL_BOLD, text_color=TEXT_PRI).pack(side="right", padx=8)

            row.bind("<Button-1>", lambda e, oid=o["id"]: self._select_order(oid))

    # ── Order Operations ───────────────────────────────────────────────────────
    def _load_customers(self):
        self._all_customers = get_all_customers()
        options = ["Walk-in Customer"] + [f"{c['name']} ({c['phone'] or 'No Phone'})" for c in self._all_customers]
        self.cust_menu.configure(values=options)

    def _new_order(self):
        ok, res = create_order()
        if ok:
            self._current_order_id = res
            self._order_items_cache = []
            self.order_num_lbl.configure(text=f"3. Order Items (Order #{self._current_order_id})")
            self._render_order_items()
            self._load_recent_orders()
            mb.showinfo("New Order", f"Order #{self._current_order_id} created successfully!")
        else:
            mb.showerror("Error", str(res))

    def _ensure_active_order(self):
        if not self._current_order_id:
            ok, res = create_order()
            if ok:
                self._current_order_id = res
                self.order_num_lbl.configure(text=f"3. Order Items (Order #{self._current_order_id})")
                return True
            return False
        return True

    def _add_item_to_order(self, item):
        if not self._ensure_active_order():
            mb.showerror("Error", "Could not initialize active order.")
            return

        ok, msg = add_order_item(self._current_order_id, item["id"], 1, float(item["price"]))
        if ok:
            self._refresh_order_items()
        else:
            mb.showerror("Validation Error", msg)

    def _refresh_order_items(self):
        if not self._current_order_id:
            return
        self._order_items_cache = get_order_items(self._current_order_id)
        self._render_order_items()

    def _render_order_items(self):
        for w in self.items_table_frame.winfo_children():
            w.destroy()

        if not self._order_items_cache:
            ctk.CTkLabel(self.items_table_frame, text="No items added yet. Click '+ Add' on any menu item above.",
                         font=FONT_SMALL, text_color=TEXT_SEC).pack(pady=20)
            self._update_summary(0.0)
            return

        subtotal = 0.0
        total_items_count = 0

        for idx, it in enumerate(self._order_items_cache):
            row_bg = BG_CARD if idx % 2 == 0 else BG_CARD_ALT
            row = ctk.CTkFrame(self.items_table_frame, fg_color=row_bg, corner_radius=6, height=38)
            row.pack(fill="x", pady=2)
            row.pack_propagate(False)

            line_tot = it["line_total"]
            subtotal += line_tot
            total_items_count += it["quantity"]

            ctk.CTkLabel(row, text=str(idx + 1), font=FONT_SMALL, text_color=TEXT_SEC, width=30, anchor="w").pack(side="left", padx=4)
            ctk.CTkLabel(row, text=it["name"], font=FONT_SMALL_BOLD, text_color=TEXT_PRI, width=190, anchor="w").pack(side="left", padx=4)
            ctk.CTkLabel(row, text=f"₹ {it['unit_price']:.2f}", font=FONT_SMALL, text_color=TEXT_PRI, width=85, anchor="w").pack(side="left", padx=4)

            # Quantity with - and + buttons
            q_box = ctk.CTkFrame(row, fg_color="transparent", width=110)
            q_box.pack(side="left", padx=4)

            ctk.CTkButton(
                q_box, text="−", width=24, height=24, font=FONT_SMALL_BOLD,
                fg_color=BG_CARD_ALT, text_color=TEXT_PRI, border_color=BORDER, border_width=1,
                command=lambda item=it: self._decrement_qty(item)
            ).pack(side="left", padx=2)

            ctk.CTkLabel(q_box, text=str(it["quantity"]), font=FONT_SMALL_BOLD, width=28).pack(side="left")

            ctk.CTkButton(
                q_box, text="+", width=24, height=24, font=FONT_SMALL_BOLD,
                fg_color=BG_CARD_ALT, text_color=TEXT_PRI, border_color=BORDER, border_width=1,
                command=lambda item=it: self._increment_qty(item)
            ).pack(side="left", padx=2)

            ctk.CTkLabel(row, text=f"₹ {line_tot:.2f}", font=FONT_SMALL_BOLD, text_color=PRIMARY, width=90, anchor="w").pack(side="left", padx=4)

            # Delete icon button
            ctk.CTkButton(
                row, text="🗑", width=26, height=26, font=FONT_TINY,
                fg_color=DANGER_BG, text_color=DANGER, hover_color="#FCA5A5", corner_radius=6,
                command=lambda item=it: self._delete_line_item(item)
            ).pack(side="left", padx=4)

        self._update_summary(subtotal, total_items_count)

    def _increment_qty(self, it):
        add_order_item(self._current_order_id, it["menu_item_id"], 1, it["unit_price"])
        self._refresh_order_items()

    def _decrement_qty(self, it):
        if it["quantity"] > 1:
            # We decrement by removing and re-adding or updating DB directly
            try:
                from database.db import get_connection
                conn = get_connection()
                conn.execute("UPDATE order_items SET quantity = quantity - 1 WHERE id=?", (it["id"],))
                conn.commit()
                conn.close()
            except Exception:
                pass
        else:
            remove_order_item(it["id"])
        self._refresh_order_items()

    def _delete_line_item(self, it):
        remove_order_item(it["id"])
        self._refresh_order_items()

    def _clear_order(self):
        if not self._current_order_id:
            return
        if mb.askyesno("Clear Order", "Remove all items from this order?"):
            for it in self._order_items_cache:
                remove_order_item(it["id"])
            self._refresh_order_items()

    def _update_summary(self, subtotal, count=0):
        self.totals_label.configure(text=f"Total Items: {count}   |   Total: ₹ {subtotal:,.2f}")
        self.subtotal_lbl_title.configure(text=f"Subtotal ({count} items)")
        self.subtotal_val_lbl.configure(text=f"₹ {subtotal:,.2f}")

        # Discount
        disc_val = round(subtotal * self._discount_pct, 2)
        after_disc = max(0.0, subtotal - disc_val)
        tax_val = round(after_disc * 0.05, 2)
        grand = round(after_disc + tax_val, 2)

        self.tax_val_lbl.configure(text=f"₹ {tax_val:,.2f}")
        self.grand_total_lbl.configure(text=f"₹ {grand:,.2f}")

    def _on_discount_change(self, val):
        pct = int(val.replace("%", "")) / 100.0
        self._discount_pct = pct
        self._render_order_items()

    def _select_order(self, order_id):
        self._current_order_id = order_id
        self.order_num_lbl.configure(text=f"3. Order Items (Order #{self._current_order_id})")
        self._refresh_order_items()

    def _save_order(self):
        if not self._current_order_id:
            mb.showwarning("Order", "No active order to save.")
            return
        mb.showinfo("Order Saved", f"Order #{self._current_order_id} saved successfully!")
        self._load_recent_orders()

    def _proceed_to_billing(self):
        if not self._current_order_id:
            mb.showwarning("Order", "Please create an order with items first.")
            return
        if not self._order_items_cache:
            mb.showwarning("Order", "Order cannot be empty. Please add menu items.")
            return

        import gui.pages.billing_page as bp
        bp._pending_order_id = self._current_order_id

        # Switch to billing page
        main_win = self.master.master
        if hasattr(main_win, "_show_page"):
            main_win._show_page("billing")
            # Trigger load_pending
            if "billing" in main_win._pages:
                main_win._pages["billing"]._load_pending()
