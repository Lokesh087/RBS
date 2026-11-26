# gui/pages/logs_page.py – Modern Error Logs & System Diagnostics
import os
import tkinter.messagebox as mb
import customtkinter as ctk

from gui.theme import *
from gui.components import Card, PageHeader, StatCard, Badge, SearchBar
from database.db import get_connection
from quality.error_logger import log_error


def _get_all_logs(limit: int = 250) -> list[dict]:
    try:
        conn = get_connection()
        rows = conn.execute(
            "SELECT * FROM error_logs ORDER BY timestamp DESC LIMIT ?", (limit,)
        ).fetchall()
        conn.close()
        return [dict(r) for r in rows]
    except Exception as e:
        log_error("LogsPage", "Failed to fetch logs", str(e))
        return []


class LogsPage(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color=BG_PAGE)
        self._all_logs = []
        self._selected_log = None
        self._current_filter = "ALL"
        self._build()
        self._load()

    def _build(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        # ── 1. Page Header ─────────────────────────────────────────────────────
        self.header = PageHeader(
            self,
            title="⚠️  Error Logs & Diagnostics",
            subtitle="Q09 Feature 5 – Inspect application errors, system warnings, and diagnostic traces.",
            breadcrumbs=["Dashboard", "Error Logs"],
            action_text="Refresh Logs",
            action_icon="⟳",
            action_color=PRIMARY,
            action_cmd=self._load,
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

        # Left Column: Table Card
        table_card = Card(content)
        table_card.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        table_card.grid_rowconfigure(2, weight=1)
        table_card.grid_columnconfigure(0, weight=1)

        # Filter bar
        filter_box = ctk.CTkFrame(table_card, fg_color="transparent")
        filter_box.grid(row=0, column=0, sticky="ew", padx=16, pady=12)

        self.search_bar = SearchBar(filter_box, placeholder="Search message, module, details...", width=220)
        self.search_bar.pack(side="left", padx=(0, 8))

        # Level filter buttons
        self.level_buttons = {}
        for lvl in ["ALL", "ERROR", "WARNING", "INFO"]:
            btn = ctk.CTkButton(
                filter_box, text=lvl, width=65, height=36, font=FONT_TINY,
                fg_color=PRIMARY if lvl == "ALL" else BG_CARD_ALT,
                text_color="white" if lvl == "ALL" else TEXT_PRI,
                border_color=BORDER, border_width=1,
                command=lambda l=lvl: self._filter_by_level(l)
            )
            btn.pack(side="left", padx=2)
            self.level_buttons[lvl] = btn

        # Table header
        cols = [("#", 30), ("Timestamp", 125), ("Level", 80), ("Module", 95), ("Message", 220), ("Details", 120)]
        th = ctk.CTkFrame(table_card, fg_color=BG_CARD_ALT, corner_radius=6, height=34)
        th.grid(row=1, column=0, sticky="ew", padx=14, pady=(0, 4))
        for col_name, w in cols:
            ctk.CTkLabel(th, text=col_name, font=FONT_SMALL_BOLD, text_color=TEXT_SEC, width=w, anchor="w").pack(side="left", padx=4)

        self.table_scroll = ctk.CTkScrollableFrame(table_card, fg_color="transparent")
        self.table_scroll.grid(row=2, column=0, sticky="nsew", padx=10, pady=(0, 10))

        # Right Column: Inspector Card
        self.inspect_card = Card(content)
        self.inspect_card.grid(row=0, column=1, sticky="nsew", padx=(10, 0))
        self.inspect_card.grid_rowconfigure(2, weight=1)
        self.inspect_card.grid_columnconfigure(0, weight=1)

        i_header = ctk.CTkFrame(self.inspect_card, fg_color="transparent")
        i_header.grid(row=0, column=0, sticky="ew", padx=16, pady=(16, 8))
        ctk.CTkLabel(i_header, text="🔍  Error Diagnostic Inspector", font=FONT_H2, text_color=TEXT_PRI).pack(side="left")

        # Summary box
        self.sum_box = ctk.CTkFrame(self.inspect_card, fg_color=BG_CARD_ALT, corner_radius=8, border_width=1, border_color=BORDER)
        self.sum_box.grid(row=1, column=0, sticky="ew", padx=16, pady=(0, 10))
        self.sum_lbl = ctk.CTkLabel(self.sum_box, text="Select any log record from the table to inspect details.",
                                    font=FONT_SMALL, text_color=TEXT_SEC, wraplength=320, justify="left")
        self.sum_lbl.pack(anchor="w", padx=12, pady=10)

        # Full stack trace / details text
        ctk.CTkLabel(self.inspect_card, text="Detailed Trace / Stack Info:", font=FONT_SMALL_BOLD, text_color=TEXT_SEC).grid(
            row=2, column=0, sticky="w", padx=16, pady=(0, 4)
        )
        self.detail_text = ctk.CTkTextbox(
            self.inspect_card, font=FONT_MONO, fg_color="#F8FAFC", text_color=TEXT_PRI,
            border_width=1, border_color=BORDER, corner_radius=8
        )
        self.detail_text.grid(row=3, column=0, sticky="nsew", padx=16, pady=(0, 12))
        self.detail_text.configure(state="disabled")

        # Action button: Copy
        ctk.CTkButton(
            self.inspect_card, text="📋 Copy Diagnostic Trace", font=FONT_H3, fg_color=PRIMARY,
            hover_color=PRIMARY_HOVER, height=38, corner_radius=8, command=self._copy_log
        ).grid(row=4, column=0, sticky="ew", padx=16, pady=(0, 16))

    def _load(self):
        self._all_logs = _get_all_logs()
        self._render_stats()
        self._render_table(self._all_logs)

    def _render_stats(self):
        for w in self.stats_row.winfo_children():
            w.destroy()

        total = len(self._all_logs)
        errors = sum(1 for l in self._all_logs if l["level"] == "ERROR")
        warnings = sum(1 for l in self._all_logs if l["level"] == "WARNING")
        infos = sum(1 for l in self._all_logs if l["level"] == "INFO")

        cards = [
            ("Total Logs", str(total), "📄", "Latest 250 records", PRIMARY, PRIMARY_LIGHT),
            ("Errors", str(errors), "❌", "Caught exceptions", DANGER if errors else SUCCESS, DANGER_BG if errors else SUCCESS_BG),
            ("Warnings", str(warnings), "⚠️", "Potential anomalies", WARNING, WARNING_BG),
            ("Info Messages", str(infos), "ℹ️", "Normal transactions", INFO, INFO_BG),
        ]

        for i, (title, val, icon, trend, col, bg) in enumerate(cards):
            card = StatCard(self.stats_row, title=title, value=val, icon=icon, trend_text=trend,
                            trend_color=col, accent_color=col, icon_bg=bg)
            card.grid(row=0, column=i, padx=6, sticky="ew")

    def _render_table(self, logs):
        for w in self.table_scroll.winfo_children():
            w.destroy()

        if not logs:
            ctk.CTkLabel(self.table_scroll, text="No log entries matching criteria.", font=FONT_BODY, text_color=TEXT_SEC).pack(pady=40)
            return

        level_styles = {
            "ERROR": (DANGER, DANGER_BG),
            "WARNING": (WARNING, WARNING_BG),
            "INFO": (INFO, INFO_BG),
        }

        for idx, log in enumerate(logs):
            row_bg = BG_CARD if idx % 2 == 0 else BG_CARD_ALT
            row = ctk.CTkFrame(self.table_scroll, fg_color=row_bg, corner_radius=6, height=36)
            row.pack(fill="x", pady=2)
            row.pack_propagate(False)

            lvl = log["level"]
            col, bg = level_styles.get(lvl, (TEXT_PRI, BG_CARD_ALT))

            ctk.CTkLabel(row, text=str(idx + 1), font=FONT_SMALL, text_color=TEXT_SEC, width=30, anchor="w").pack(side="left", padx=4)
            ctk.CTkLabel(row, text=log["timestamp"][:19], font=FONT_TINY, text_color=TEXT_SEC, width=125, anchor="w").pack(side="left", padx=4)

            # Level badge
            b_frame = ctk.CTkFrame(row, fg_color="transparent", width=80)
            b_frame.pack(side="left", padx=4)
            Badge(b_frame, text=lvl, fg_color=bg, text_color=col).pack(anchor="w")

            ctk.CTkLabel(row, text=log["module"], font=FONT_SMALL, text_color=TEXT_SEC, width=95, anchor="w").pack(side="left", padx=4)
            ctk.CTkLabel(row, text=log["message"][:32] + ("…" if len(log["message"]) > 32 else ""),
                         font=FONT_SMALL, text_color=TEXT_PRI, width=220, anchor="w").pack(side="left", padx=4)
            ctk.CTkLabel(row, text=(log.get("details") or "—")[:18] + "…",
                         font=FONT_TINY, text_color=TEXT_SEC, width=120, anchor="w").pack(side="left", padx=4)

            row.bind("<Button-1>", lambda e, l=log: self._select_log(l))
            for ch in row.winfo_children():
                ch.bind("<Button-1>", lambda e, l=log: self._select_log(l))

    def _select_log(self, log):
        self._selected_log = log
        self.sum_lbl.configure(
            text=f"Log ID: #{log['id']}   |   Level: {log['level']}\n"
                 f"Timestamp: {log['timestamp']}\n"
                 f"Module: {log['module']}\n"
                 f"Message: {log['message']}"
        )

        trace_text = f"--- LOG DIAGNOSTIC DUMP ---\n" \
                     f"Timestamp: {log['timestamp']}\n" \
                     f"Level:     {log['level']}\n" \
                     f"Module:    {log['module']}\n" \
                     f"Message:   {log['message']}\n\n" \
                     f"--- DETAILS / STACK TRACE ---\n" \
                     f"{log.get('details') or 'No additional stack trace captured.'}"

        self.detail_text.configure(state="normal")
        self.detail_text.delete("1.0", "end")
        self.detail_text.insert("1.0", trace_text)
        self.detail_text.configure(state="disabled")

    def _filter_by_level(self, level: str):
        self._current_filter = level
        for lvl, btn in self.level_buttons.items():
            if lvl == level:
                btn.configure(fg_color=PRIMARY, text_color="white")
            else:
                btn.configure(fg_color=BG_CARD_ALT, text_color=TEXT_PRI)

        if level == "ALL":
            self._render_table(self._all_logs)
        else:
            filtered = [l for l in self._all_logs if l["level"] == level]
            self._render_table(filtered)

    def _copy_log(self):
        if not self._selected_log:
            return
        root = self.winfo_toplevel()
        root.clipboard_clear()
        root.clipboard_append(self.detail_text.get("1.0", "end"))
        mb.showinfo("Copied", "Diagnostic details copied to clipboard.")
