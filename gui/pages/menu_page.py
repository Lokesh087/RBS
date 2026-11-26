# gui/pages/menu_page.py – Modern Menu Management for Spice Garden
import os
import tkinter.messagebox as mb
import customtkinter as ctk
from PIL import Image

from gui.theme import *
from gui.components import Card, PageHeader, StatCard, Badge, SearchBar
from modules.menu import (
    add_menu_item, get_all_menu_items,
    update_menu_item, delete_menu_item,
)

CATEGORIES = [
    "All Categories", "Starter", "Main Course", "Bread", "Rice",
    "South Indian", "Fast Food", "Beverage", "Dessert", "Other"
]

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


class MenuPage(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color=BG_PAGE)
        self._selected_id = None
        self._all_items = []
        self._img_cache = {}
        self._build()
        self._load_items()

    def _build(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        # ── 1. Page Header ─────────────────────────────────────────────────────
        self.header = PageHeader(
            self,
            title="🍽  Menu Management",
            subtitle="Add, edit, delete, and configure restaurant menu items and prices.",
            breadcrumbs=["Dashboard", "Menu Management"],
            action_text="Add New Item",
            action_icon="➕",
            action_color=PRIMARY,
            action_cmd=self._start_add_new,
        )
        self.header.grid(row=0, column=0, sticky="ew", padx=24, pady=(20, 10))

        # ── 2. Stat Cards Row ──────────────────────────────────────────────────
        self.stats_row = ctk.CTkFrame(self, fg_color="transparent")
        self.stats_row.grid(row=1, column=0, sticky="ew", padx=24, pady=(0, 12))
        self.stats_row.grid_columnconfigure((0, 1, 2, 3), weight=1)

        # ── 3. Main Split Content ──────────────────────────────────────────────
        content = ctk.CTkFrame(self, fg_color="transparent")
        content.grid(row=2, column=0, sticky="nsew", padx=24, pady=(0, 20))
        content.grid_columnconfigure(0, weight=65)
        content.grid_columnconfigure(1, weight=35)
        content.grid_rowconfigure(0, weight=1)

        # Left: Items Table Card
        table_card = Card(content)
        table_card.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        table_card.grid_rowconfigure(2, weight=1)
        table_card.grid_columnconfigure(0, weight=1)

        # Filter bar
        filter_box = ctk.CTkFrame(table_card, fg_color="transparent")
        filter_box.grid(row=0, column=0, sticky="ew", padx=16, pady=12)

        self.search_bar = SearchBar(filter_box, placeholder="Search menu items...", width=220)
        self.search_bar.pack(side="left", padx=(0, 8))

        self.cat_filter_var = ctk.StringVar(value="All Categories")
        self.cat_filter = ctk.CTkOptionMenu(
            filter_box, values=CATEGORIES, variable=self.cat_filter_var,
            font=FONT_BODY, height=36, fg_color=BG_CARD_ALT, text_color=TEXT_PRI,
            button_color=BORDER, command=lambda _: self._apply_filter()
        )
        self.cat_filter.pack(side="left", padx=(0, 8))

        self.status_filter_var = ctk.StringVar(value="All Status")
        self.status_filter = ctk.CTkOptionMenu(
            filter_box, values=["All Status", "Available", "Unavailable"],
            variable=self.status_filter_var, font=FONT_BODY, height=36,
            fg_color=BG_CARD_ALT, text_color=TEXT_PRI, button_color=BORDER,
            command=lambda _: self._apply_filter()
        )
        self.status_filter.pack(side="left", padx=(0, 8))

        ctk.CTkButton(
            filter_box, text="Search", font=FONT_H3, fg_color=PRIMARY,
            hover_color=PRIMARY_HOVER, width=75, height=36, corner_radius=8,
            command=self._apply_filter
        ).pack(side="left", padx=4)

        ctk.CTkButton(
            filter_box, text="Reset", font=FONT_BODY, fg_color=BG_CARD,
            border_color=BORDER, border_width=1, text_color=TEXT_PRI, hover_color="#F1F5F9",
            width=65, height=36, corner_radius=8, command=self._reset_filter
        ).pack(side="left", padx=4)

        # Table header
        cols = [("#", 35), ("ID", 50), ("Photo", 60), ("Item Name", 170), ("Category", 110), ("Price (₹)", 85), ("Availability", 95), ("Actions", 70)]
        th = ctk.CTkFrame(table_card, fg_color=BG_CARD_ALT, corner_radius=6, height=36)
        th.grid(row=1, column=0, sticky="ew", padx=14, pady=(0, 4))
        for col_name, w in cols:
            ctk.CTkLabel(th, text=col_name, font=FONT_SMALL_BOLD, text_color=TEXT_SEC, width=w, anchor="w").pack(side="left", padx=4)

        # Table scroll rows
        self.table_scroll = ctk.CTkScrollableFrame(table_card, fg_color="transparent")
        self.table_scroll.grid(row=2, column=0, sticky="nsew", padx=10, pady=(0, 10))

        # Right: Add / Edit Item Form Card
        self.form_card = Card(content)
        self.form_card.grid(row=0, column=1, sticky="nsew", padx=(10, 0))
        self.form_card.grid_columnconfigure(0, weight=1)
        self._build_form()

    # ── Add / Edit Form ────────────────────────────────────────────────────────
    def _build_form(self):
        self.form_title = ctk.CTkLabel(self.form_card, text="Add / Edit Menu Item", font=FONT_H2, text_color=TEXT_PRI)
        self.form_title.pack(anchor="w", padx=20, pady=(20, 14))

        # Item Name
        ctk.CTkLabel(self.form_card, text="Item Name *", font=FONT_SMALL_BOLD, text_color=TEXT_SEC).pack(anchor="w", padx=20, pady=(0, 2))
        self.name_entry = ctk.CTkEntry(
            self.form_card, placeholder_text="e.g. Paneer Butter Masala",
            height=38, font=FONT_BODY, fg_color=BG_CARD_ALT, border_color=BORDER
        )
        self.name_entry.pack(fill="x", padx=20, pady=(0, 12))

        # Category & Price in 2 columns
        cp_row = ctk.CTkFrame(self.form_card, fg_color="transparent")
        cp_row.pack(fill="x", padx=20, pady=(0, 12))
        cp_row.grid_columnconfigure((0, 1), weight=1)

        # Category
        cat_box = ctk.CTkFrame(cp_row, fg_color="transparent")
        cat_box.grid(row=0, column=0, sticky="ew", padx=(0, 6))
        ctk.CTkLabel(cat_box, text="Category *", font=FONT_SMALL_BOLD, text_color=TEXT_SEC).pack(anchor="w", pady=(0, 2))
        self.cat_var = ctk.StringVar(value=CATEGORIES[1])
        self.cat_menu = ctk.CTkOptionMenu(
            cat_box, values=CATEGORIES[1:], variable=self.cat_var,
            height=38, font=FONT_BODY, fg_color=BG_CARD_ALT, text_color=TEXT_PRI, button_color=BORDER
        )
        self.cat_menu.pack(fill="x")

        # Price
        price_box = ctk.CTkFrame(cp_row, fg_color="transparent")
        price_box.grid(row=0, column=1, sticky="ew", padx=(6, 0))
        ctk.CTkLabel(price_box, text="Price (₹) *", font=FONT_SMALL_BOLD, text_color=TEXT_SEC).pack(anchor="w", pady=(0, 2))
        self.price_entry = ctk.CTkEntry(
            price_box, placeholder_text="e.g. 220",
            height=38, font=FONT_BODY, fg_color=BG_CARD_ALT, border_color=BORDER
        )
        self.price_entry.pack(fill="x")

        # Description
        ctk.CTkLabel(self.form_card, text="Description", font=FONT_SMALL_BOLD, text_color=TEXT_SEC).pack(anchor="w", padx=20, pady=(0, 2))
        self.desc_entry = ctk.CTkEntry(
            self.form_card, placeholder_text="Rich and aromatic specialty...",
            height=38, font=FONT_BODY, fg_color=BG_CARD_ALT, border_color=BORDER
        )
        self.desc_entry.pack(fill="x", padx=20, pady=(0, 12))

        # Image preview box
        ctk.CTkLabel(self.form_card, text="Dish Image", font=FONT_SMALL_BOLD, text_color=TEXT_SEC).pack(anchor="w", padx=20, pady=(0, 4))
        self.img_preview_frame = ctk.CTkFrame(self.form_card, height=80, fg_color=BG_CARD_ALT, border_width=1, border_color=BORDER, corner_radius=8)
        self.img_preview_frame.pack(fill="x", padx=20, pady=(0, 12))
        self.img_preview_frame.pack_propagate(False)

        self.img_preview_lbl = ctk.CTkLabel(self.img_preview_frame, text="🍲 Dish Preview", font=FONT_SMALL, text_color=TEXT_SEC)
        self.img_preview_lbl.place(relx=0.5, rely=0.5, anchor="center")

        # Availability
        ctk.CTkLabel(self.form_card, text="Availability Status *", font=FONT_SMALL_BOLD, text_color=TEXT_SEC).pack(anchor="w", padx=20, pady=(0, 2))
        self.avail_var = ctk.StringVar(value="Available")
        self.avail_menu = ctk.CTkOptionMenu(
            self.form_card, values=["Available", "Unavailable"], variable=self.avail_var,
            height=38, font=FONT_BODY, fg_color=BG_CARD_ALT, text_color=TEXT_PRI, button_color=BORDER
        )
        self.avail_menu.pack(fill="x", padx=20, pady=(0, 14))

        # Validation message
        self.msg_label = ctk.CTkLabel(self.form_card, text="", font=FONT_SMALL, text_color=SUCCESS, wraplength=280)
        self.msg_label.pack(padx=20, pady=(0, 8))

        # Buttons
        btn_box = ctk.CTkFrame(self.form_card, fg_color="transparent")
        btn_box.pack(fill="x", padx=20, pady=(0, 8))
        btn_box.grid_columnconfigure((0, 1), weight=1)

        self.save_btn = ctk.CTkButton(
            btn_box, text="Save Item", font=FONT_H3, fg_color=PRIMARY, hover_color=PRIMARY_HOVER,
            height=40, corner_radius=8, command=self._save
        )
        self.save_btn.grid(row=0, column=0, sticky="ew", padx=(0, 6))

        ctk.CTkButton(
            btn_box, text="Cancel", font=FONT_BODY, fg_color=BG_CARD, border_color=BORDER, border_width=1,
            text_color=TEXT_PRI, hover_color="#F1F5F9", height=40, corner_radius=8, command=self._clear
        ).grid(row=0, column=1, sticky="ew", padx=(6, 0))

        # Delete button (only when editing)
        self.delete_btn = ctk.CTkButton(
            self.form_card, text="🗑 Delete Selected Item", font=FONT_SMALL_BOLD,
            fg_color=DANGER, hover_color="#B91C1C", height=34, corner_radius=8,
            command=self._delete
        )
        self.delete_btn.pack(fill="x", padx=20, pady=(4, 20))
        self.delete_btn.configure(state="disabled")

    # ── Data Operations ────────────────────────────────────────────────────────
    def _load_items(self):
        self._all_items = get_all_menu_items()
        self._render_stats()
        self._render_table(self._all_items)

    def _render_stats(self):
        for w in self.stats_row.winfo_children():
            w.destroy()

        total = len(self._all_items)
        avail = sum(1 for item in self._all_items if item["available"])
        unavail = total - avail
        cats = len(set(item["category"] for item in self._all_items))

        cards = [
            ("Total Menu Items", str(total), "🍽", "All catalog items", PRIMARY, PRIMARY_LIGHT),
            ("Available Items", str(avail), "✅", f"{(avail/total*100) if total else 0:.0f}% available", SUCCESS, SUCCESS_BG),
            ("Unavailable Items", str(unavail), "❌", "Out of stock", DANGER, DANGER_BG),
            ("Categories", str(cats), "🏷", "Food groupings", INFO, INFO_BG),
        ]

        for i, (title, val, icon, trend, col, bg) in enumerate(cards):
            card = StatCard(self.stats_row, title=title, value=val, icon=icon, trend_text=trend,
                            trend_color=col, accent_color=col, icon_bg=bg)
            card.grid(row=0, column=i, padx=6, sticky="ew")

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
                    pil = Image.open(p).resize((40, 26))
                    self._img_cache[matched] = ctk.CTkImage(light_image=pil, dark_image=pil, size=(40, 26))
                except Exception:
                    self._img_cache[matched] = None
            else:
                self._img_cache[matched] = None

        return self._img_cache.get(matched)

    def _render_table(self, items):
        for w in self.table_scroll.winfo_children():
            w.destroy()

        if not items:
            ctk.CTkLabel(self.table_scroll, text="No items found.", font=FONT_BODY, text_color=TEXT_SEC).pack(pady=40)
            return

        for idx, item in enumerate(items):
            row_bg = BG_CARD if idx % 2 == 0 else BG_CARD_ALT
            row = ctk.CTkFrame(self.table_scroll, fg_color=row_bg, corner_radius=6, height=42)
            row.pack(fill="x", pady=2)
            row.pack_propagate(False)

            is_avail = bool(item["available"])

            ctk.CTkLabel(row, text=str(idx + 1), font=FONT_SMALL, text_color=TEXT_SEC, width=35, anchor="w").pack(side="left", padx=4)
            ctk.CTkLabel(row, text=f"M{item['id']:03d}", font=FONT_SMALL_BOLD, text_color=TEXT_SEC, width=50, anchor="w").pack(side="left", padx=4)

            # Dish Photo / Icon
            photo = self._get_dish_image(item["name"])
            photo_box = ctk.CTkFrame(row, fg_color="transparent", width=60)
            photo_box.pack(side="left", padx=4)
            if photo:
                ctk.CTkLabel(photo_box, text="", image=photo).pack(anchor="w")
            else:
                ctk.CTkLabel(photo_box, text="🍲", font=FONT_BODY).pack(anchor="w")

            ctk.CTkLabel(row, text=item["name"], font=FONT_SMALL_BOLD, text_color=TEXT_PRI, width=170, anchor="w").pack(side="left", padx=4)

            # Category pill
            cat_frame = ctk.CTkFrame(row, fg_color="transparent", width=110)
            cat_frame.pack(side="left", padx=4)
            Badge(cat_frame, text=item["category"], fg_color=PRIMARY_LIGHT, text_color=PRIMARY).pack(anchor="w")

            ctk.CTkLabel(row, text=f"₹ {item['price']:.2f}", font=FONT_SMALL_BOLD, text_color=TEXT_PRI, width=85, anchor="w").pack(side="left", padx=4)

            # Availability badge
            st_frame = ctk.CTkFrame(row, fg_color="transparent", width=95)
            st_frame.pack(side="left", padx=4)
            Badge(
                st_frame, text="Available" if is_avail else "Unavailable",
                fg_color=SUCCESS_BG if is_avail else DANGER_BG,
                text_color=SUCCESS if is_avail else DANGER
            ).pack(anchor="w")

            # Actions
            act_box = ctk.CTkFrame(row, fg_color="transparent", width=70)
            act_box.pack(side="left", padx=4)

            edit_btn = ctk.CTkButton(
                act_box, text="✏️", width=28, height=28, font=FONT_TINY,
                fg_color=PRIMARY_LIGHT, text_color=PRIMARY, hover_color="#CBEEDB", corner_radius=6,
                command=lambda it=item: self._select_item(it)
            )
            edit_btn.pack(side="left", padx=2)

            del_btn = ctk.CTkButton(
                act_box, text="🗑", width=28, height=28, font=FONT_TINY,
                fg_color=DANGER_BG, text_color=DANGER, hover_color="#FCA5A5", corner_radius=6,
                command=lambda it=item: self._confirm_delete_item(it)
            )
            del_btn.pack(side="left", padx=2)

            row.bind("<Button-1>", lambda e, it=item: self._select_item(it))

    def _select_item(self, item):
        self._selected_id = item["id"]
        self.form_title.configure(text=f"Edit Item: {item['name']}")
        self.name_entry.delete(0, "end")
        self.name_entry.insert(0, item["name"])
        self.price_entry.delete(0, "end")
        self.price_entry.insert(0, str(item["price"]))
        self.cat_var.set(item["category"])
        self.avail_var.set("Available" if item["available"] else "Unavailable")
        self.delete_btn.configure(state="normal")
        self.msg_label.configure(text=f"Editing: {item['name']}", text_color=PRIMARY)

        # Update preview
        photo = self._get_dish_image(item["name"])
        for w in self.img_preview_frame.winfo_children():
            w.destroy()
        if photo:
            ctk.CTkLabel(self.img_preview_frame, text="", image=photo).place(relx=0.5, rely=0.5, anchor="center")
        else:
            ctk.CTkLabel(self.img_preview_frame, text="🍲 " + item["name"], font=FONT_SMALL_BOLD, text_color=TEXT_PRI).place(relx=0.5, rely=0.5, anchor="center")

    def _start_add_new(self):
        self._clear()
        self.name_entry.focus()

    def _save(self):
        name = self.name_entry.get().strip()
        price = self.price_entry.get().strip()
        cat = self.cat_var.get()
        avail = 1 if self.avail_var.get() == "Available" else 0

        if self._selected_id:
            ok, msg = update_menu_item(self._selected_id, name, cat, price, avail)
        else:
            ok, msg = add_menu_item(name, cat, price)

        self.msg_label.configure(text=msg, text_color=SUCCESS if ok else DANGER)
        if ok:
            self._clear()
            self._load_items()

    def _delete(self):
        if not self._selected_id:
            return
        if mb.askyesno("Confirm Delete", "Are you sure you want to delete this menu item?"):
            ok, msg = delete_menu_item(self._selected_id)
            self.msg_label.configure(text=msg, text_color=SUCCESS if ok else DANGER)
            if ok:
                self._clear()
                self._load_items()

    def _confirm_delete_item(self, item):
        if mb.askyesno("Confirm Delete", f"Delete '{item['name']}' from menu?"):
            ok, msg = delete_menu_item(item["id"])
            if ok:
                self._clear()
                self._load_items()

    def _clear(self):
        self._selected_id = None
        self.form_title.configure(text="Add / Edit Menu Item")
        self.name_entry.delete(0, "end")
        self.price_entry.delete(0, "end")
        self.desc_entry.delete(0, "end")
        self.cat_var.set(CATEGORIES[1])
        self.avail_var.set("Available")
        self.delete_btn.configure(state="disabled")
        self.msg_label.configure(text="")
        for w in self.img_preview_frame.winfo_children():
            w.destroy()
        ctk.CTkLabel(self.img_preview_frame, text="🍲 Dish Preview", font=FONT_SMALL, text_color=TEXT_SEC).place(relx=0.5, rely=0.5, anchor="center")

    def _apply_filter(self):
        query = self.search_bar.get().strip().lower()
        cat = self.cat_filter_var.get()
        status = self.status_filter_var.get()

        res = self._all_items
        if cat != "All Categories":
            res = [i for i in res if i["category"] == cat]
        if status == "Available":
            res = [i for i in res if i["available"] == 1]
        elif status == "Unavailable":
            res = [i for i in res if i["available"] == 0]

        if query:
            res = [i for i in res if query in i["name"].lower() or query in i["category"].lower()]

        self._render_table(res)

    def _reset_filter(self):
        self.search_bar.set("")
        self.cat_filter_var.set("All Categories")
        self.status_filter_var.set("All Status")
        self._render_table(self._all_items)
