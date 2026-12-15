import customtkinter as ctk

from database.db import get_connection
from gui.components import Card, PageHeader, Badge
from gui.theme import *
from quality.validator import ValidationError, require_positive_float


class InventoryPage(ctk.CTkFrame):
    """Kitchen stock view with simple, traceable restock/use controls."""
    def __init__(self, master):
        super().__init__(master, fg_color=BG_PAGE)
        self._build()
        self._load_items()

    def _build(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)
        PageHeader(self, title="🥬 Kitchen Inventory",
                   subtitle="Review stock levels and record use or restocking.",
                   breadcrumbs=["Kitchen", "Inventory"]).grid(row=0, column=0, sticky="ew", padx=24, pady=(20, 10))
        self.list = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.list.grid(row=1, column=0, sticky="nsew", padx=24, pady=(0, 20))

    def _load_items(self):
        for child in self.list.winfo_children():
            child.destroy()
        conn = get_connection()
        try:
            items = conn.execute("SELECT * FROM kitchen_inventory ORDER BY item_name").fetchall()
        finally:
            conn.close()
        if not items:
            ctk.CTkLabel(self.list, text="No inventory items are configured.", text_color=TEXT_SEC).pack(pady=24)
        for item in items:
            card = Card(self.list)
            card.pack(fill="x", pady=5)
            status = "Low stock" if item["quantity"] <= item["min_threshold"] else "In range"
            color, bg = (DANGER, DANGER_BG) if status == "Low stock" else (SUCCESS, SUCCESS_BG)
            ctk.CTkLabel(card, text=item["item_name"], font=FONT_SMALL_BOLD, text_color=TEXT_PRI).pack(side="left", padx=14, pady=12)
            ctk.CTkLabel(card, text=f"{item['quantity']:g} {item['unit']}  ·  minimum {item['min_threshold']:g}",
                         font=FONT_SMALL, text_color=TEXT_SEC).pack(side="left", padx=10)
            Badge(card, text=status, fg_color=bg, text_color=color).pack(side="left", padx=8)
            amount = ctk.CTkEntry(card, width=80, placeholder_text="Amount")
            amount.pack(side="right", padx=(4, 10), pady=8)
            ctk.CTkButton(card, text="Use", width=70, command=lambda iid=item["id"], ent=amount: self._adjust(iid, ent, -1)).pack(side="right", padx=4)
            ctk.CTkButton(card, text="Restock", width=80, command=lambda iid=item["id"], ent=amount: self._adjust(iid, ent, 1),
                          fg_color=PRIMARY, hover_color=PRIMARY_HOVER).pack(side="right", padx=4)

    def _adjust(self, item_id, entry, direction):
        try:
            amount = require_positive_float(entry.get(), "Amount")
        except ValidationError:
            entry.configure(border_color=DANGER)
            return
        conn = get_connection()
        try:
            row = conn.execute("SELECT quantity FROM kitchen_inventory WHERE id=?", (item_id,)).fetchone()
            if not row:
                return
            new_quantity = row["quantity"] + direction * amount
            if new_quantity < 0:
                entry.configure(border_color=DANGER)
                return
            conn.execute("UPDATE kitchen_inventory SET quantity=?, updated_at=CURRENT_TIMESTAMP WHERE id=?", (new_quantity, item_id))
            conn.commit()
        finally:
            conn.close()
        self._load_items()
