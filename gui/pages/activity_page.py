# gui/pages/activity_page.py – Activity Logs & Audit Trail for Spice Garden
import json
import tkinter as tk
import tkinter.messagebox as mb
import customtkinter as ctk

from gui.theme import *
from gui.components import Card, PageHeader, StatCard, Badge, SearchBar
from database.db import get_connection
from quality.error_logger import log_error


class ActivityPage(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color=BG_PAGE)
        self._all_activities = []
        self._selected_item = None
        self._build()
        self._load_activities()

    def _build(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        # Header
        self.header = PageHeader(
            self,
            title="📝  Activity Logs",
            subtitle="Track user activities, system transactions, and security events in real-time.",
            breadcrumbs=["Dashboard", "Activity Logs"],
            action_text="Refresh",
            action_icon="⟳",
            action_color=PRIMARY,
            action_cmd=self._load_activities,
        )
        self.header.grid(row=0, column=0, sticky="ew", padx=24, pady=(20, 10))

        # Stats row
        self.stats_row = ctk.CTkFrame(self, fg_color="transparent")
        self.stats_row.grid(row=1, column=0, sticky="ew", padx=24, pady=(0, 12))
        self.stats_row.grid_columnconfigure((0, 1, 2, 3), weight=1)

        # Main content: Left table (65%), Right inspector (35%)
        content = ctk.CTkFrame(self, fg_color="transparent")
        content.grid(row=2, column=0, sticky="nsew", padx=24, pady=(0, 20))
        content.grid_columnconfigure(0, weight=65)
        content.grid_columnconfigure(1, weight=35)
        content.grid_rowconfigure(0, weight=1)

        # Left: Table Card
        table_card = Card(content)
        table_card.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        table_card.grid_rowconfigure(2, weight=1)
        table_card.grid_columnconfigure(0, weight=1)

        # Filter bar
        filter_box = ctk.CTkFrame(table_card, fg_color="transparent")
        filter_box.grid(row=0, column=0, sticky="ew", padx=16, pady=12)

        self.search_bar = SearchBar(filter_box, placeholder="Search logs, modules, actions...", width=240)
        self.search_bar.pack(side="left", padx=(0, 10))

        self.module_var = ctk.StringVar(value="All Modules")
        self.module_opt = ctk.CTkOptionMenu(
            filter_box, values=["All Modules", "Billing", "Menu", "Orders", "Login", "Quality", "Settings"],
            variable=self.module_var, height=36, font=FONT_BODY, fg_color=BG_CARD_ALT,
            text_color=TEXT_PRI, button_color=BORDER, command=lambda _: self._apply_filter()
        )
        self.module_opt.pack(side="left", padx=(0, 8))

        ctk.CTkButton(
            filter_box, text="Filter", font=FONT_H3, fg_color=PRIMARY, hover_color=PRIMARY_HOVER,
            width=70, height=36, corner_radius=8, command=self._apply_filter
        ).pack(side="left", padx=4)

        ctk.CTkButton(
            filter_box, text="Reset", font=FONT_BODY, fg_color=BG_CARD, border_color=BORDER, border_width=1,
            text_color=TEXT_PRI, hover_color="#F1F5F9", width=65, height=36, corner_radius=8,
            command=self._reset_filter
        ).pack(side="left", padx=4)

        # Columns
        cols = [("#", 35), ("Date & Time", 125), ("User", 75), ("Action", 75), ("Module", 90), ("Description", 180), ("Status", 70)]
        th = ctk.CTkFrame(table_card, fg_color=BG_CARD_ALT, corner_radius=6, height=36)
        th.grid(row=1, column=0, sticky="ew", padx=14, pady=(0, 4))
        for col_name, col_w in cols:
            ctk.CTkLabel(th, text=col_name, font=FONT_SMALL_BOLD, text_color=TEXT_SEC, width=col_w, anchor="w").pack(side="left", padx=6, pady=6)

        # Rows scroll
        self.table_scroll = ctk.CTkScrollableFrame(table_card, fg_color="transparent")
        self.table_scroll.grid(row=2, column=0, sticky="nsew", padx=10, pady=(0, 10))

        # Right: Log Inspector Card
        self.inspect_card = Card(content)
        self.inspect_card.grid(row=0, column=1, sticky="nsew", padx=(10, 0))
        self.inspect_card.grid_rowconfigure(2, weight=1)
        self.inspect_card.grid_columnconfigure(0, weight=1)

        i_header = ctk.CTkFrame(self.inspect_card, fg_color="transparent")
        i_header.grid(row=0, column=0, sticky="ew", padx=16, pady=(16, 8))
        ctk.CTkLabel(i_header, text="🔍  Activity Details", font=FONT_H2, text_color=TEXT_PRI).pack(side="left")

        # Summary box
        self.detail_frame = ctk.CTkFrame(self.inspect_card, fg_color=BG_CARD_ALT, corner_radius=8, border_width=1, border_color=BORDER)
        self.detail_frame.grid(row=1, column=0, sticky="ew", padx=16, pady=(0, 10))

        self.detail_title = ctk.CTkLabel(self.detail_frame, text="Select a log row to view details", font=FONT_SMALL_BOLD, text_color=TEXT_SEC)
        self.detail_title.pack(anchor="w", padx=12, pady=10)

        # Raw JSON data box
        raw_header = ctk.CTkFrame(self.inspect_card, fg_color="transparent")
        raw_header.grid(row=2, column=0, sticky="ew", padx=16, pady=(0, 4))
        ctk.CTkLabel(raw_header, text="📄 Raw Audit Record", font=FONT_SMALL_BOLD, text_color=TEXT_SEC).pack(side="left")

        self.raw_box = ctk.CTkTextbox(
            self.inspect_card, font=FONT_MONO, fg_color="#F8FAFC", text_color=TEXT_PRI,
            border_width=1, border_color=BORDER, corner_radius=8
        )
        self.raw_box.grid(row=3, column=0, sticky="nsew", padx=16, pady=(0, 12))
        self.raw_box.configure(state="disabled")

        # Copy button
        ctk.CTkButton(
            self.inspect_card, text="📋 Copy Log Details", font=FONT_H3, fg_color=PRIMARY,
            hover_color=PRIMARY_HOVER, height=38, corner_radius=8, command=self._copy_log
        ).grid(row=4, column=0, sticky="ew", padx=16, pady=(0, 16))

    def _load_activities(self):
        activities = []
        try:
            conn = get_connection()
            # 1. Error logs
            err_rows = conn.execute("SELECT id, timestamp, level, module, message, details FROM error_logs ORDER BY timestamp DESC LIMIT 60").fetchall()
            for r in err_rows:
                act = "Error" if r["level"] == "ERROR" else ("Warning" if r["level"] == "WARNING" else "Info")
                activities.append({
                    "id": f"LOG-{r['id']:04d}",
                    "timestamp": r["timestamp"][:19],
                    "user": "Admin",
                    "action": act,
                    "module": r["module"],
                    "description": r["message"],
                    "details": r["details"] or "",
                    "ip": "127.0.0.1",
                    "status": "Success" if r["level"] != "ERROR" else "Error",
                })

            # 2. Bills generated
            bill_rows = conn.execute("SELECT id, order_id, total, created_at FROM bills ORDER BY created_at DESC LIMIT 30").fetchall()
            for b in bill_rows:
                activities.append({
                    "id": f"BILL-{b['id']:04d}",
                    "timestamp": b["created_at"][:19],
                    "user": "Admin",
                    "action": "Generate",
                    "module": "Billing",
                    "description": f"Generated invoice for Order #{b['order_id']} total ₹{b['total']:.2f}",
                    "details": f"Order ID: {b['order_id']}, Total: ₹{b['total']}",
                    "ip": "192.168.1.10",
                    "status": "Success",
                })

            # 3. Orders placed
            order_rows = conn.execute("SELECT id, status, created_at FROM orders ORDER BY created_at DESC LIMIT 30").fetchall()
            for o in order_rows:
                activities.append({
                    "id": f"ORD-{o['id']:04d}",
                    "timestamp": o["created_at"][:19],
                    "user": "Admin",
                    "action": "Create",
                    "module": "Orders",
                    "description": f"Created new order #{o['id']} ({o['status']})",
                    "details": f"Status: {o['status']}",
                    "ip": "192.168.1.10",
                    "status": "Success",
                })

            conn.close()
        except Exception as e:
            log_error("ActivityLogs", "Failed to fetch activities", str(e))

        # Sort combined by timestamp descending
        activities.sort(key=lambda x: x["timestamp"], reverse=True)
        self._all_activities = activities

        self._render_stats()
        self._render_table(self._all_activities)

    def _render_stats(self):
        for w in self.stats_row.winfo_children():
            w.destroy()

        total = len(self._all_activities)
        sys_acts = sum(1 for a in self._all_activities if a["module"] in ["Billing", "Orders", "Menu"])
        sec_events = sum(1 for a in self._all_activities if a["module"] in ["Login", "Auth", "Security"])
        errors = sum(1 for a in self._all_activities if a["status"] == "Error")

        cards = [
            ("Total Activities", str(total), "📝", "+100% audited", PRIMARY, PRIMARY_LIGHT),
            ("Unique Users", "1 Active", "👤", "Admin Session", INFO, INFO_BG),
            ("System Actions", str(sys_acts), "⚙", "Orders & Billing", WARNING, WARNING_BG),
            ("Alerts / Errors", str(errors), "🛡", "Security & System", DANGER if errors else SUCCESS, DANGER_BG if errors else SUCCESS_BG),
        ]

        for i, (title, val, icon, trend, col, bg) in enumerate(cards):
            card = StatCard(self.stats_row, title=title, value=val, icon=icon, trend_text=trend,
                            trend_color=col, accent_color=col, icon_bg=bg)
            card.grid(row=0, column=i, padx=6, sticky="ew")

    def _render_table(self, items):
        for w in self.table_scroll.winfo_children():
            w.destroy()

        if not items:
            ctk.CTkLabel(self.table_scroll, text="No activities match the search filter.", font=FONT_BODY, text_color=TEXT_SEC).pack(pady=40)
            return

        action_colors = {
            "Login": (SUCCESS, SUCCESS_BG),
            "Create": (INFO, INFO_BG),
            "Generate": (PRIMARY, PRIMARY_LIGHT),
            "Update": (WARNING, WARNING_BG),
            "Delete": (DANGER, DANGER_BG),
            "Error": (DANGER, DANGER_BG),
            "Warning": (WARNING, WARNING_BG),
            "Info": (INFO, INFO_BG),
        }

        for idx, act in enumerate(items):
            row_bg = BG_CARD if idx % 2 == 0 else BG_CARD_ALT
            row = ctk.CTkFrame(self.table_scroll, fg_color=row_bg, corner_radius=6, height=38)
            row.pack(fill="x", pady=2)
            row.pack_propagate(False)

            txt_col, bg_col = action_colors.get(act["action"], (TEXT_PRI, BG_CARD_ALT))

            ctk.CTkLabel(row, text=str(idx + 1), font=FONT_SMALL, text_color=TEXT_SEC, width=35, anchor="w").pack(side="left", padx=6)
            ctk.CTkLabel(row, text=act["timestamp"][:16], font=FONT_TINY, text_color=TEXT_SEC, width=125, anchor="w").pack(side="left", padx=6)
            ctk.CTkLabel(row, text=act["user"], font=FONT_SMALL_BOLD, text_color=TEXT_PRI, width=75, anchor="w").pack(side="left", padx=6)

            # Action badge
            b_frame = ctk.CTkFrame(row, fg_color="transparent", width=75)
            b_frame.pack(side="left", padx=6)
            Badge(b_frame, text=act["action"], fg_color=bg_col, text_color=txt_col).pack(anchor="w")

            ctk.CTkLabel(row, text=act["module"], font=FONT_SMALL, text_color=TEXT_SEC, width=90, anchor="w").pack(side="left", padx=6)
            ctk.CTkLabel(row, text=act["description"][:28] + ("…" if len(act["description"]) > 28 else ""),
                         font=FONT_SMALL, text_color=TEXT_PRI, width=180, anchor="w").pack(side="left", padx=6)

            # Status
            st_frame = ctk.CTkFrame(row, fg_color="transparent", width=70)
            st_frame.pack(side="left", padx=6)
            is_ok = act["status"] == "Success"
            Badge(st_frame, text=act["status"], fg_color=SUCCESS_BG if is_ok else DANGER_BG,
                  text_color=SUCCESS if is_ok else DANGER).pack(anchor="w")

            # Click handler
            row.bind("<Button-1>", lambda e, a=act: self._select(a))
            for ch in row.winfo_children():
                ch.bind("<Button-1>", lambda e, a=act: self._select(a))

    def _select(self, item):
        self._selected_item = item
        # Detail frame
        for w in self.detail_frame.winfo_children():
            w.destroy()

        ctk.CTkLabel(self.detail_frame, text=f"📌 {item['id']} • {item['module']}", font=FONT_H3, text_color=TEXT_PRI).pack(anchor="w", padx=12, pady=(10, 4))
        ctk.CTkLabel(self.detail_frame, text=f"Time: {item['timestamp']}   |   User: {item['user']}", font=FONT_TINY, text_color=TEXT_SEC).pack(anchor="w", padx=12, pady=(0, 2))
        ctk.CTkLabel(self.detail_frame, text=f"Description: {item['description']}", font=FONT_SMALL, text_color=TEXT_PRI, wraplength=320, justify="left").pack(anchor="w", padx=12, pady=(0, 8))

        # Raw JSON
        raw_json = json.dumps(item, indent=2)
        self.raw_box.configure(state="normal")
        self.raw_box.delete("1.0", "end")
        self.raw_box.insert("1.0", raw_json)
        self.raw_box.configure(state="disabled")

    def _apply_filter(self):
        query = self.search_bar.get().strip().lower()
        mod = self.module_var.get()

        res = self._all_activities
        if mod != "All Modules":
            res = [a for a in res if mod.lower() in a["module"].lower()]

        if query:
            res = [
                a for a in res
                if query in a["id"].lower()
                or query in a["description"].lower()
                or query in a["module"].lower()
                or query in a["action"].lower()
            ]
        self._render_table(res)

    def _reset_filter(self):
        self.search_bar.set("")
        self.module_var.set("All Modules")
        self._render_table(self._all_activities)

    def _copy_log(self):
        if not self._selected_item:
            return
        import tkinter as tk
        root = self.winfo_toplevel()
        root.clipboard_clear()
        root.clipboard_append(json.dumps(self._selected_item, indent=2))
        mb.showinfo("Copied", "Log data copied to clipboard.")
