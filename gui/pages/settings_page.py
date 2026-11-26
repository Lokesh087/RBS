# gui/pages/settings_page.py – System Settings for Spice Garden
import json
import os
import shutil
import tkinter.filedialog as fd
import tkinter.messagebox as mb
import customtkinter as ctk

from gui.theme import *
from gui.components import Card, PageHeader
from database.db import DB_PATH, init_db
from quality.error_logger import log_info, log_error

CONFIG_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "settings_config.json")

DEFAULT_SETTINGS = {
    "restaurant_name": "Spice Garden",
    "tagline": "Good Food, Good Mood",
    "owner_name": "Lokesh Pargain",
    "contact": "+91 9876543210",
    "email": "spicegarden@gmail.com",
    "alt_contact": "+91 9123456780",
    "address": "123 Food Street, Pune, Maharashtra - 411001",
    "city": "Pune",
    "state": "Maharashtra",
    "pincode": "411001",
    "invoice_prefix": "INV-",
    "starting_number": "1001",
    "invoice_format": "Standard (A4)",
    "currency": "INR (₹)",
    "gst_enabled": True,
    "gst_rate": "5.0",
    "service_charge_enabled": False,
    "service_charge_rate": "0.0",
    "rounding_enabled": True,
    "theme": "Light (Green)",
    "date_format": "DD-MM-YYYY",
    "time_format": "12 Hour (AM/PM)",
    "auto_logout": "30",
}


def load_settings():
    if os.path.exists(CONFIG_PATH):
        try:
            with open(CONFIG_PATH, "r") as f:
                saved = json.load(f)
                res = DEFAULT_SETTINGS.copy()
                res.update(saved)
                return res
        except Exception:
            pass
    return DEFAULT_SETTINGS.copy()


def save_settings(data):
    try:
        with open(CONFIG_PATH, "w") as f:
            json.dump(data, f, indent=4)
        log_info("Settings", "Settings saved successfully.")
        return True, "Settings updated successfully."
    except Exception as e:
        log_error("Settings", "Failed to save settings", str(e))
        return False, str(e)


class SettingsPage(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color=BG_PAGE)
        self.settings = load_settings()
        self._build()

    def _build(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        # Header
        self.header = PageHeader(
            self,
            title="⚙  System Settings",
            subtitle="Configure restaurant details, billing preferences, and system data.",
            breadcrumbs=["Dashboard", "System Settings"],
            action_text="Save All Changes",
            action_icon="💾",
            action_color=PRIMARY,
            action_cmd=self._save_all,
        )
        self.header.grid(row=0, column=0, sticky="ew", padx=24, pady=(20, 10))

        # Scrollable content frame
        scroll = ctk.CTkScrollableFrame(self, fg_color="transparent")
        scroll.grid(row=1, column=0, sticky="nsew", padx=24, pady=(0, 20))
        scroll.grid_columnconfigure(0, weight=60)
        scroll.grid_columnconfigure(1, weight=40)

        # ── Card 1: Restaurant Profile ─────────────────────────────────────────
        prof_card = Card(scroll)
        prof_card.grid(row=0, column=0, sticky="nsew", padx=(0, 10), pady=(0, 14))

        prof_title = ctk.CTkFrame(prof_card, fg_color="transparent")
        prof_title.pack(fill="x", padx=16, pady=(16, 12))
        ctk.CTkLabel(prof_title, text="🏪  Restaurant Information", font=FONT_H2, text_color=TEXT_PRI).pack(side="left")

        form1 = ctk.CTkFrame(prof_card, fg_color="transparent")
        form1.pack(fill="x", padx=16, pady=(0, 16))
        form1.grid_columnconfigure((0, 1), weight=1)

        # Fields
        self.fields = {}
        row_fields = [
            ("Restaurant Name *", "restaurant_name", "Tagline", "tagline"),
            ("Owner Name", "owner_name", "Contact Number", "contact"),
            ("Email Address", "email", "Alternate Number", "alt_contact"),
        ]

        for r, (l1, k1, l2, k2) in enumerate(row_fields):
            # Col 0
            box1 = ctk.CTkFrame(form1, fg_color="transparent")
            box1.grid(row=r, column=0, sticky="ew", padx=(0, 8), pady=6)
            ctk.CTkLabel(box1, text=l1, font=FONT_SMALL_BOLD, text_color=TEXT_SEC).pack(anchor="w", pady=(0, 2))
            e1 = ctk.CTkEntry(box1, font=FONT_BODY, height=36, fg_color=BG_CARD_ALT, border_color=BORDER)
            e1.pack(fill="x")
            e1.insert(0, str(self.settings.get(k1, "")))
            self.fields[k1] = e1

            # Col 1
            box2 = ctk.CTkFrame(form1, fg_color="transparent")
            box2.grid(row=r, column=1, sticky="ew", padx=(8, 0), pady=6)
            ctk.CTkLabel(box2, text=l2, font=FONT_SMALL_BOLD, text_color=TEXT_SEC).pack(anchor="w", pady=(0, 2))
            e2 = ctk.CTkEntry(box2, font=FONT_BODY, height=36, fg_color=BG_CARD_ALT, border_color=BORDER)
            e2.pack(fill="x")
            e2.insert(0, str(self.settings.get(k2, "")))
            self.fields[k2] = e2

        # Full width address
        addr_box = ctk.CTkFrame(prof_card, fg_color="transparent")
        addr_box.pack(fill="x", padx=16, pady=(0, 16))
        ctk.CTkLabel(addr_box, text="Full Address", font=FONT_SMALL_BOLD, text_color=TEXT_SEC).pack(anchor="w", pady=(0, 2))
        self.fields["address"] = ctk.CTkEntry(addr_box, font=FONT_BODY, height=36, fg_color=BG_CARD_ALT, border_color=BORDER)
        self.fields["address"].pack(fill="x")
        self.fields["address"].insert(0, str(self.settings.get("address", "")))

        # City, State, PIN
        csp_box = ctk.CTkFrame(prof_card, fg_color="transparent")
        csp_box.pack(fill="x", padx=16, pady=(0, 20))
        csp_box.grid_columnconfigure((0, 1, 2), weight=1)

        for ci, (label, key) in enumerate([("City", "city"), ("State", "state"), ("PIN Code", "pincode")]):
            b = ctk.CTkFrame(csp_box, fg_color="transparent")
            b.grid(row=0, column=ci, sticky="ew", padx=4)
            ctk.CTkLabel(b, text=label, font=FONT_SMALL_BOLD, text_color=TEXT_SEC).pack(anchor="w", pady=(0, 2))
            e = ctk.CTkEntry(b, font=FONT_BODY, height=36, fg_color=BG_CARD_ALT, border_color=BORDER)
            e.pack(fill="x")
            e.insert(0, str(self.settings.get(key, "")))
            self.fields[key] = e

        # ── Card 2: Operating Hours & Quick Stats (Right Col 0) ──────────────────
        hours_card = Card(scroll)
        hours_card.grid(row=0, column=1, sticky="nsew", padx=(10, 0), pady=(0, 14))

        ctk.CTkLabel(hours_card, text="⏰  Business Operating Hours", font=FONT_H2, text_color=TEXT_PRI).pack(
            anchor="w", padx=16, pady=(16, 12)
        )
        days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
        for day in days:
            d_row = ctk.CTkFrame(hours_card, fg_color="transparent")
            d_row.pack(fill="x", padx=16, pady=3)
            ctk.CTkCheckBox(d_row, text=day, font=FONT_BODY, fg_color=PRIMARY, text_color=TEXT_PRI,
                            checkmark_color="white", width=110, height=20).pack(side="left")
            ctk.CTkLabel(d_row, text="09:00 AM  –  11:00 PM", font=FONT_SMALL, text_color=TEXT_SEC).pack(side="right")

        ctk.CTkFrame(hours_card, height=1, fg_color=BORDER).pack(fill="x", padx=16, pady=12)
        ctk.CTkLabel(hours_card, text="Status: Open for orders 🟢", font=FONT_SMALL_BOLD, text_color=SUCCESS).pack(
            anchor="w", padx=16, pady=(0, 16)
        )

        # ── Card 3: Billing & Tax Configuration ────────────────────────────────
        bill_card = Card(scroll)
        bill_card.grid(row=1, column=0, sticky="nsew", padx=(0, 10), pady=(0, 14))

        ctk.CTkLabel(bill_card, text="💰  Billing & Tax Settings", font=FONT_H2, text_color=TEXT_PRI).pack(
            anchor="w", padx=16, pady=(16, 12)
        )

        b_grid = ctk.CTkFrame(bill_card, fg_color="transparent")
        b_grid.pack(fill="x", padx=16, pady=(0, 16))
        b_grid.grid_columnconfigure((0, 1), weight=1)

        # Invoice Prefix & Starting No.
        p_box = ctk.CTkFrame(b_grid, fg_color="transparent")
        p_box.grid(row=0, column=0, sticky="ew", padx=(0, 8), pady=6)
        ctk.CTkLabel(p_box, text="Invoice Prefix", font=FONT_SMALL_BOLD, text_color=TEXT_SEC).pack(anchor="w")
        self.fields["invoice_prefix"] = ctk.CTkEntry(p_box, font=FONT_BODY, height=36, fg_color=BG_CARD_ALT, border_color=BORDER)
        self.fields["invoice_prefix"].pack(fill="x")
        self.fields["invoice_prefix"].insert(0, str(self.settings.get("invoice_prefix", "INV-")))

        s_box = ctk.CTkFrame(b_grid, fg_color="transparent")
        s_box.grid(row=0, column=1, sticky="ew", padx=(8, 0), pady=6)
        ctk.CTkLabel(s_box, text="Starting Number", font=FONT_SMALL_BOLD, text_color=TEXT_SEC).pack(anchor="w")
        self.fields["starting_number"] = ctk.CTkEntry(s_box, font=FONT_BODY, height=36, fg_color=BG_CARD_ALT, border_color=BORDER)
        self.fields["starting_number"].pack(fill="x")
        self.fields["starting_number"].insert(0, str(self.settings.get("starting_number", "1001")))

        # GST Rate
        gst_box = ctk.CTkFrame(b_grid, fg_color="transparent")
        gst_box.grid(row=1, column=0, sticky="ew", padx=(0, 8), pady=6)
        ctk.CTkLabel(gst_box, text="Standard GST Rate (%)", font=FONT_SMALL_BOLD, text_color=TEXT_SEC).pack(anchor="w")
        self.fields["gst_rate"] = ctk.CTkEntry(gst_box, font=FONT_BODY, height=36, fg_color=BG_CARD_ALT, border_color=BORDER)
        self.fields["gst_rate"].pack(fill="x")
        self.fields["gst_rate"].insert(0, str(self.settings.get("gst_rate", "5.0")))

        # Currency
        cur_box = ctk.CTkFrame(b_grid, fg_color="transparent")
        cur_box.grid(row=1, column=1, sticky="ew", padx=(8, 0), pady=6)
        ctk.CTkLabel(cur_box, text="Currency Symbol", font=FONT_SMALL_BOLD, text_color=TEXT_SEC).pack(anchor="w")
        self.fields["currency"] = ctk.CTkEntry(cur_box, font=FONT_BODY, height=36, fg_color=BG_CARD_ALT, border_color=BORDER)
        self.fields["currency"].pack(fill="x")
        self.fields["currency"].insert(0, str(self.settings.get("currency", "INR (₹)")))

        # Toggles
        self.gst_toggle = ctk.CTkSwitch(bill_card, text="Enable GST on Invoices", font=FONT_BODY,
                                        progress_color=PRIMARY, text_color=TEXT_PRI)
        self.gst_toggle.pack(anchor="w", padx=16, pady=4)
        if self.settings.get("gst_enabled", True):
            self.gst_toggle.select()

        self.round_toggle = ctk.CTkSwitch(bill_card, text="Auto-round Grand Total to Nearest Rupee", font=FONT_BODY,
                                          progress_color=PRIMARY, text_color=TEXT_PRI)
        self.round_toggle.pack(anchor="w", padx=16, pady=(4, 16))
        if self.settings.get("rounding_enabled", True):
            self.round_toggle.select()

        # ── Card 4: Backup & Data Management ───────────────────────────────────
        data_card = Card(scroll)
        data_card.grid(row=1, column=1, sticky="nsew", padx=(10, 0), pady=(0, 14))

        ctk.CTkLabel(data_card, text="💾  Data Management & Backup", font=FONT_H2, text_color=TEXT_PRI).pack(
            anchor="w", padx=16, pady=(16, 12)
        )

        ctk.CTkLabel(data_card, text="Create full backups of your restaurant SQLite database and restore when needed.",
                     font=FONT_SMALL, text_color=TEXT_SEC, wraplength=340, justify="left").pack(anchor="w", padx=16, pady=(0, 12))

        ctk.CTkButton(
            data_card, text="📥 Create Full Backup", font=FONT_H3, fg_color=PRIMARY,
            hover_color=PRIMARY_HOVER, height=38, corner_radius=8, command=self._backup_db
        ).pack(fill="x", padx=16, pady=6)

        ctk.CTkButton(
            data_card, text="📤 Restore From Backup", font=FONT_BODY, fg_color=BG_CARD,
            border_color=BORDER, border_width=1, text_color=TEXT_PRI, hover_color="#F1F5F9",
            height=38, corner_radius=8, command=self._restore_db
        ).pack(fill="x", padx=16, pady=6)

        ctk.CTkFrame(data_card, height=1, fg_color=BORDER).pack(fill="x", padx=16, pady=12)

        self.status_msg = ctk.CTkLabel(data_card, text="", font=FONT_SMALL, text_color=SUCCESS, wraplength=320)
        self.status_msg.pack(padx=16, pady=(0, 16))

    def _save_all(self):
        new_data = {}
        for k, entry in self.fields.items():
            new_data[k] = entry.get().strip()

        new_data["gst_enabled"] = bool(self.gst_toggle.get())
        new_data["rounding_enabled"] = bool(self.round_toggle.get())

        ok, msg = save_settings(new_data)
        if ok:
            mb.showinfo("Settings", "System settings saved successfully!")
            self.status_msg.configure(text="✅ All changes saved successfully.", text_color=SUCCESS)
        else:
            mb.showerror("Error", f"Failed to save settings: {msg}")
            self.status_msg.configure(text=f"❌ Error: {msg}", text_color=DANGER)

    def _backup_db(self):
        dest = fd.asksaveasfilename(
            defaultextension=".db",
            filetypes=[("SQLite Database", "*.db"), ("All Files", "*.*")],
            initialfile="restaurant_backup.db",
            title="Save Database Backup"
        )
        if dest:
            try:
                shutil.copy2(DB_PATH, dest)
                mb.showinfo("Backup Successful", f"Database backed up successfully to:\n{dest}")
                self.status_msg.configure(text="✅ Database backup created.", text_color=SUCCESS)
            except Exception as e:
                mb.showerror("Backup Failed", str(e))
                self.status_msg.configure(text=f"❌ Backup failed: {e}", text_color=DANGER)

    def _restore_db(self):
        src = fd.askopenfilename(
            filetypes=[("SQLite Database", "*.db"), ("All Files", "*.*")],
            title="Select Backup Database to Restore"
        )
        if src:
            if mb.askyesno("Confirm Restore", "Are you sure you want to restore? Current data will be replaced."):
                try:
                    shutil.copy2(src, DB_PATH)
                    mb.showinfo("Restore Successful", "Database restored successfully! Restart app to refresh all caches.")
                    self.status_msg.configure(text="✅ Database restored successfully.", text_color=SUCCESS)
                except Exception as e:
                    mb.showerror("Restore Failed", str(e))
                    self.status_msg.configure(text=f"❌ Restore failed: {e}", text_color=DANGER)
