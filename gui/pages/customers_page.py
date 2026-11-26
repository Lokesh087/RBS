# gui/pages/customers_page.py – Modern Customer Management for Spice Garden
import tkinter.messagebox as mb
import customtkinter as ctk

from gui.theme import *
from gui.components import Card, PageHeader, StatCard, Badge, SearchBar
from modules.customers import (
    add_customer, get_all_customers,
    update_customer, delete_customer,
)
from database.db import get_connection

AVATAR_COLORS = [
    ("#10B981", "#E8F7EE"),  # Emerald
    ("#3B82F6", "#EFF6FF"),  # Blue
    ("#8B5CF6", "#F3E8FF"),  # Purple
    ("#EC4899", "#FCE7F3"),  # Pink
    ("#F59E0B", "#FEF3C7"),  # Amber
    ("#06B6D4", "#CFFAFE"),  # Cyan
]


class CustomersPage(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color=BG_PAGE)
        self._selected_id = None
        self._all_customers = []
        self._build()
        self._load()

    def _build(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        # ── 1. Page Header ─────────────────────────────────────────────────────
        self.header = PageHeader(
            self,
            title="👥  Customer Management",
            subtitle="Manage your restaurant guests, contacts, customer loyalty, and order history.",
            breadcrumbs=["Dashboard", "Customer Management"],
            action_text="Add New Customer",
            action_icon="➕",
            action_color=PRIMARY,
            action_cmd=self._start_add_new,
        )
        self.header.grid(row=0, column=0, sticky="ew", padx=24, pady=(20, 10))

        # ── 2. Stat Cards Row ──────────────────────────────────────────────────
        self.stats_row = ctk.CTkFrame(self, fg_color="transparent")
        self.stats_row.grid(row=1, column=0, sticky="ew", padx=24, pady=(0, 12))
        self.stats_row.grid_columnconfigure((0, 1, 2, 3), weight=1)

        # ── 3. Split Content ───────────────────────────────────────────────────
        content = ctk.CTkFrame(self, fg_color="transparent")
        content.grid(row=2, column=0, sticky="nsew", padx=24, pady=(0, 20))
        content.grid_columnconfigure(0, weight=65)
        content.grid_columnconfigure(1, weight=35)
        content.grid_rowconfigure(0, weight=1)

        # Left: Customer Table Card
        table_card = Card(content)
        table_card.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        table_card.grid_rowconfigure(2, weight=1)
        table_card.grid_columnconfigure(0, weight=1)

        # Filter bar
        filter_box = ctk.CTkFrame(table_card, fg_color="transparent")
        filter_box.grid(row=0, column=0, sticky="ew", padx=16, pady=12)

        self.search_bar = SearchBar(filter_box, placeholder="Search by name, phone, email...", width=240)
        self.search_bar.pack(side="left", padx=(0, 8))

        self.type_filter_var = ctk.StringVar(value="All Customer Types")
        self.type_filter = ctk.CTkOptionMenu(
            filter_box, values=["All Customer Types", "Regular", "Frequent", "VIP"],
            variable=self.type_filter_var, font=FONT_BODY, height=36,
            fg_color=BG_CARD_ALT, text_color=TEXT_PRI, button_color=BORDER,
            command=lambda _: self._apply_filter()
        )
        self.type_filter.pack(side="left", padx=(0, 8))

        ctk.CTkButton(
            filter_box, text="Filter", font=FONT_H3, fg_color=PRIMARY,
            hover_color=PRIMARY_HOVER, width=75, height=36, corner_radius=8,
            command=self._apply_filter
        ).pack(side="left", padx=4)

        ctk.CTkButton(
            filter_box, text="Reset", font=FONT_BODY, fg_color=BG_CARD,
            border_color=BORDER, border_width=1, text_color=TEXT_PRI, hover_color="#F1F5F9",
            width=65, height=36, corner_radius=8, command=self._reset_filter
        ).pack(side="left", padx=4)

        # Table header
        cols = [("#", 35), ("ID", 50), ("Customer Name", 180), ("Phone Number", 110), ("Email", 160), ("Joined", 90), ("Status", 75), ("Actions", 65)]
        th = ctk.CTkFrame(table_card, fg_color=BG_CARD_ALT, corner_radius=6, height=36)
        th.grid(row=1, column=0, sticky="ew", padx=14, pady=(0, 4))
        for col_name, w in cols:
            ctk.CTkLabel(th, text=col_name, font=FONT_SMALL_BOLD, text_color=TEXT_SEC, width=w, anchor="w").pack(side="left", padx=4)

        # Scrollable rows
        self.table_scroll = ctk.CTkScrollableFrame(table_card, fg_color="transparent")
        self.table_scroll.grid(row=2, column=0, sticky="nsew", padx=10, pady=(0, 10))

        # Right: Add / Edit Customer Form Card
        self.form_card = Card(content)
        self.form_card.grid(row=0, column=1, sticky="nsew", padx=(10, 0))
        self.form_card.grid_columnconfigure(0, weight=1)
        self._build_form()

    # ── Form ───────────────────────────────────────────────────────────────────
    def _build_form(self):
        self.form_title = ctk.CTkLabel(self.form_card, text="Add / Edit Customer", font=FONT_H2, text_color=TEXT_PRI)
        self.form_title.pack(anchor="w", padx=20, pady=(20, 14))

        # Avatar Initial Preview Circle
        self.avatar_circle = ctk.CTkFrame(self.form_card, width=64, height=64, corner_radius=32, fg_color=PRIMARY_LIGHT)
        self.avatar_circle.pack(pady=(0, 12))
        self.avatar_circle.pack_propagate(False)

        self.avatar_lbl = ctk.CTkLabel(self.avatar_circle, text="👤", font=("Segoe UI", 24, "bold"), text_color=PRIMARY)
        self.avatar_lbl.place(relx=0.5, rely=0.5, anchor="center")

        # Name
        ctk.CTkLabel(self.form_card, text="Customer Name *", font=FONT_SMALL_BOLD, text_color=TEXT_SEC).pack(anchor="w", padx=20, pady=(0, 2))
        self.name_entry = ctk.CTkEntry(
            self.form_card, placeholder_text="e.g. Rahul Sharma",
            height=38, font=FONT_BODY, fg_color=BG_CARD_ALT, border_color=BORDER
        )
        self.name_entry.pack(fill="x", padx=20, pady=(0, 12))
        self.name_entry.bind("<KeyRelease>", self._update_avatar_preview)

        # Phone
        ctk.CTkLabel(self.form_card, text="Phone Number (10 digits)", font=FONT_SMALL_BOLD, text_color=TEXT_SEC).pack(anchor="w", padx=20, pady=(0, 2))
        self.phone_entry = ctk.CTkEntry(
            self.form_card, placeholder_text="e.g. 9876543210",
            height=38, font=FONT_BODY, fg_color=BG_CARD_ALT, border_color=BORDER
        )
        self.phone_entry.pack(fill="x", padx=20, pady=(0, 12))

        # Email
        ctk.CTkLabel(self.form_card, text="Email Address", font=FONT_SMALL_BOLD, text_color=TEXT_SEC).pack(anchor="w", padx=20, pady=(0, 2))
        self.email_entry = ctk.CTkEntry(
            self.form_card, placeholder_text="e.g. rahul@example.com",
            height=38, font=FONT_BODY, fg_color=BG_CARD_ALT, border_color=BORDER
        )
        self.email_entry.pack(fill="x", padx=20, pady=(0, 12))

        # Type & Status row
        ts_row = ctk.CTkFrame(self.form_card, fg_color="transparent")
        ts_row.pack(fill="x", padx=20, pady=(0, 12))
        ts_row.grid_columnconfigure((0, 1), weight=1)

        t_box = ctk.CTkFrame(ts_row, fg_color="transparent")
        t_box.grid(row=0, column=0, sticky="ew", padx=(0, 6))
        ctk.CTkLabel(t_box, text="Customer Type", font=FONT_SMALL_BOLD, text_color=TEXT_SEC).pack(anchor="w", pady=(0, 2))
        self.type_var = ctk.StringVar(value="Regular")
        self.type_menu = ctk.CTkOptionMenu(
            t_box, values=["Regular", "Frequent", "VIP"], variable=self.type_var,
            height=38, font=FONT_BODY, fg_color=BG_CARD_ALT, text_color=TEXT_PRI, button_color=BORDER
        )
        self.type_menu.pack(fill="x")

        s_box = ctk.CTkFrame(ts_row, fg_color="transparent")
        s_box.grid(row=0, column=1, sticky="ew", padx=(6, 0))
        ctk.CTkLabel(s_box, text="Status", font=FONT_SMALL_BOLD, text_color=TEXT_SEC).pack(anchor="w", pady=(0, 2))
        self.status_var = ctk.StringVar(value="Active")
        self.status_menu = ctk.CTkOptionMenu(
            s_box, values=["Active", "Inactive"], variable=self.status_var,
            height=38, font=FONT_BODY, fg_color=BG_CARD_ALT, text_color=TEXT_PRI, button_color=BORDER
        )
        self.status_menu.pack(fill="x")

        # Validation message
        self.msg = ctk.CTkLabel(self.form_card, text="", font=FONT_SMALL, text_color=SUCCESS, wraplength=280)
        self.msg.pack(padx=20, pady=(0, 8))

        # Buttons
        btn_box = ctk.CTkFrame(self.form_card, fg_color="transparent")
        btn_box.pack(fill="x", padx=20, pady=(0, 8))
        btn_box.grid_columnconfigure((0, 1), weight=1)

        self.save_btn = ctk.CTkButton(
            btn_box, text="Save Customer", font=FONT_H3, fg_color=PRIMARY, hover_color=PRIMARY_HOVER,
            height=40, corner_radius=8, command=self._save
        )
        self.save_btn.grid(row=0, column=0, sticky="ew", padx=(0, 6))

        ctk.CTkButton(
            btn_box, text="Cancel", font=FONT_BODY, fg_color=BG_CARD, border_color=BORDER, border_width=1,
            text_color=TEXT_PRI, hover_color="#F1F5F9", height=40, corner_radius=8, command=self._clear
        ).grid(row=0, column=1, sticky="ew", padx=(6, 0))

        # Delete button
        self.del_btn = ctk.CTkButton(
            self.form_card, text="🗑 Delete Selected Customer", font=FONT_SMALL_BOLD,
            fg_color=DANGER, hover_color="#B91C1C", height=34, corner_radius=8,
            command=self._delete
        )
        self.del_btn.pack(fill="x", padx=20, pady=(4, 20))
        self.del_btn.configure(state="disabled")

    def _update_avatar_preview(self, event=None):
        name = self.name_entry.get().strip()
        if name:
            init = name[0].upper()
            self.avatar_lbl.configure(text=init)
        else:
            self.avatar_lbl.configure(text="👤")

    # ── Data Operations ────────────────────────────────────────────────────────
    def _load(self):
        self._all_customers = get_all_customers()
        self._render_stats()
        self._render_table(self._all_customers)

    def _render_stats(self):
        for w in self.stats_row.winfo_children():
            w.destroy()

        total = len(self._all_customers)
        new_cnt = sum(1 for c in self._all_customers if "2026" in str(c.get("created_at", "")))
        freq_cnt = max(1, int(total * 0.4)) if total else 0

        cards = [
            ("Total Customers", str(total), "👥", "Registered guests", PRIMARY, PRIMARY_LIGHT),
            ("New This Month", str(new_cnt), "👤", "+20% growth", SUCCESS, SUCCESS_BG),
            ("Frequent Guests", str(freq_cnt), "⭐", "Loyal diners", WARNING, WARNING_BG),
            ("Avg Orders", "3.8", "📊", "+12% repeat rate", INFO, INFO_BG),
        ]

        for i, (title, val, icon, trend, col, bg) in enumerate(cards):
            card = StatCard(self.stats_row, title=title, value=val, icon=icon, trend_text=trend,
                            trend_color=col, accent_color=col, icon_bg=bg)
            card.grid(row=0, column=i, padx=6, sticky="ew")

    def _render_table(self, customers):
        for w in self.table_scroll.winfo_children():
            w.destroy()

        if not customers:
            ctk.CTkLabel(self.table_scroll, text="No customers found.", font=FONT_BODY, text_color=TEXT_SEC).pack(pady=40)
            return

        for idx, c in enumerate(customers):
            row_bg = BG_CARD if idx % 2 == 0 else BG_CARD_ALT
            row = ctk.CTkFrame(self.table_scroll, fg_color=row_bg, corner_radius=6, height=42)
            row.pack(fill="x", pady=2)
            row.pack_propagate(False)

            # Avatar colors
            fg_col, bg_col = AVATAR_COLORS[idx % len(AVATAR_COLORS)]
            initial = (c["name"][:1] if c["name"] else "G").upper()

            ctk.CTkLabel(row, text=str(idx + 1), font=FONT_SMALL, text_color=TEXT_SEC, width=35, anchor="w").pack(side="left", padx=4)
            ctk.CTkLabel(row, text=f"C{c['id']:03d}", font=FONT_SMALL_BOLD, text_color=TEXT_SEC, width=50, anchor="w").pack(side="left", padx=4)

            # Avatar chip + Name
            name_box = ctk.CTkFrame(row, fg_color="transparent", width=180)
            name_box.pack(side="left", padx=4)

            av_badge = ctk.CTkFrame(name_box, width=26, height=26, corner_radius=13, fg_color=bg_col)
            av_badge.pack(side="left", padx=(0, 8))
            av_badge.pack_propagate(False)
            ctk.CTkLabel(av_badge, text=initial, font=FONT_SMALL_BOLD, text_color=fg_col).place(relx=0.5, rely=0.5, anchor="center")

            ctk.CTkLabel(name_box, text=c["name"], font=FONT_SMALL_BOLD, text_color=TEXT_PRI).pack(side="left")

            ctk.CTkLabel(row, text=c["phone"] or "—", font=FONT_SMALL, text_color=TEXT_PRI, width=110, anchor="w").pack(side="left", padx=4)
            ctk.CTkLabel(row, text=c["email"] or "—", font=FONT_SMALL, text_color=TEXT_SEC, width=160, anchor="w").pack(side="left", padx=4)
            ctk.CTkLabel(row, text=c["created_at"][:10], font=FONT_TINY, text_color=TEXT_SEC, width=90, anchor="w").pack(side="left", padx=4)

            st_box = ctk.CTkFrame(row, fg_color="transparent", width=75)
            st_box.pack(side="left", padx=4)
            Badge(st_box, text="Active", fg_color=SUCCESS_BG, text_color=SUCCESS).pack(anchor="w")

            # Actions
            act_box = ctk.CTkFrame(row, fg_color="transparent", width=65)
            act_box.pack(side="left", padx=4)

            edit_btn = ctk.CTkButton(
                act_box, text="✏️", width=28, height=28, font=FONT_TINY,
                fg_color=PRIMARY_LIGHT, text_color=PRIMARY, hover_color="#CBEEDB", corner_radius=6,
                command=lambda cu=c: self._select_customer(cu)
            )
            edit_btn.pack(side="left", padx=2)

            del_btn = ctk.CTkButton(
                act_box, text="🗑", width=28, height=28, font=FONT_TINY,
                fg_color=DANGER_BG, text_color=DANGER, hover_color="#FCA5A5", corner_radius=6,
                command=lambda cu=c: self._confirm_delete(cu)
            )
            del_btn.pack(side="left", padx=2)

            row.bind("<Button-1>", lambda e, cu=c: self._select_customer(cu))

    def _select_customer(self, c):
        self._selected_id = c["id"]
        self.form_title.configure(text=f"Edit: {c['name']}")
        self.name_entry.delete(0, "end"); self.name_entry.insert(0, c["name"])
        self.phone_entry.delete(0, "end"); self.phone_entry.insert(0, c["phone"] or "")
        self.email_entry.delete(0, "end"); self.email_entry.insert(0, c["email"] or "")
        self._update_avatar_preview()
        self.del_btn.configure(state="normal")
        self.msg.configure(text=f"Editing: {c['name']}", text_color=PRIMARY)

    def _start_add_new(self):
        self._clear()
        self.name_entry.focus()

    def _save(self):
        name = self.name_entry.get().strip()
        phone = self.phone_entry.get().strip()
        email = self.email_entry.get().strip()

        if self._selected_id:
            ok, msg = update_customer(self._selected_id, name, phone, email)
        else:
            ok, msg = add_customer(name, phone, email)

        self.msg.configure(text=msg, text_color=SUCCESS if ok else DANGER)
        if ok:
            self._clear()
            self._load()

    def _delete(self):
        if not self._selected_id:
            return
        if mb.askyesno("Confirm Delete", "Are you sure you want to delete this customer record?"):
            ok, msg = delete_customer(self._selected_id)
            self.msg.configure(text=msg, text_color=SUCCESS if ok else DANGER)
            if ok:
                self._clear()
                self._load()

    def _confirm_delete(self, c):
        if mb.askyesno("Confirm Delete", f"Delete customer '{c['name']}'?"):
            ok, msg = delete_customer(c["id"])
            if ok:
                self._clear()
                self._load()

    def _clear(self):
        self._selected_id = None
        self.form_title.configure(text="Add / Edit Customer")
        for entry in [self.name_entry, self.phone_entry, self.email_entry]:
            entry.delete(0, "end")
        self.avatar_lbl.configure(text="👤")
        self.del_btn.configure(state="disabled")
        self.msg.configure(text="")

    def _apply_filter(self):
        query = self.search_bar.get().strip().lower()
        res = self._all_customers
        if query:
            res = [
                c for c in res
                if query in c["name"].lower()
                or query in (c["phone"] or "").lower()
                or query in (c["email"] or "").lower()
            ]
        self._render_table(res)

    def _reset_filter(self):
        self.search_bar.set("")
        self._render_table(self._all_customers)
