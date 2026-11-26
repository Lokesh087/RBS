# gui/pages/bugs_page.py – Modern Bug Tracker (Q09 Quality Defect Tracking)
import tkinter.messagebox as mb
import customtkinter as ctk

from gui.theme import *
from gui.components import Card, PageHeader, StatCard, Badge, SearchBar
from quality.bug_tracker import (
    add_bug, get_all_bugs, update_bug_status, delete_bug,
)

SEVERITIES = ["High", "Medium", "Low"]
STATUSES = ["Open", "In Progress", "Fixed", "Closed"]
MODULES = ["Billing", "Menu", "Orders", "Customer", "Login", "Settings", "Database", "UI"]


class BugsPage(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color=BG_PAGE)
        self._selected_bug = None
        self._all_bugs = []
        self._build()
        self._load()

    def _build(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        # ── 1. Page Header ─────────────────────────────────────────────────────
        self.header = PageHeader(
            self,
            title="🐛  Bug Tracker",
            subtitle="Track, manage, and resolve software defects to achieve Q09 zero-defect standards.",
            breadcrumbs=["Dashboard", "Bug Tracker"],
            action_text="Report New Bug",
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

        # Left Column: Table Card + Details Panel below
        left_col = ctk.CTkFrame(content, fg_color="transparent")
        left_col.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        left_col.grid_rowconfigure(0, weight=65)
        left_col.grid_rowconfigure(1, weight=35)
        left_col.grid_columnconfigure(0, weight=1)

        # Bug List Table Card
        table_card = Card(left_col)
        table_card.grid(row=0, column=0, sticky="nsew", pady=(0, 10))
        table_card.grid_rowconfigure(2, weight=1)
        table_card.grid_columnconfigure(0, weight=1)

        # Filter bar
        filter_box = ctk.CTkFrame(table_card, fg_color="transparent")
        filter_box.grid(row=0, column=0, sticky="ew", padx=16, pady=12)

        self.search_bar = SearchBar(filter_box, placeholder="Search title, description, module...", width=200)
        self.search_bar.pack(side="left", padx=(0, 8))

        self.mod_filter_var = ctk.StringVar(value="All Modules")
        self.mod_menu = ctk.CTkOptionMenu(
            filter_box, values=["All Modules"] + MODULES, variable=self.mod_filter_var,
            font=FONT_BODY, height=36, fg_color=BG_CARD_ALT, text_color=TEXT_PRI, button_color=BORDER,
            command=lambda _: self._apply_filter()
        )
        self.mod_menu.pack(side="left", padx=(0, 8))

        self.sev_filter_var = ctk.StringVar(value="All Severity")
        self.sev_menu = ctk.CTkOptionMenu(
            filter_box, values=["All Severity"] + SEVERITIES, variable=self.sev_filter_var,
            font=FONT_BODY, height=36, fg_color=BG_CARD_ALT, text_color=TEXT_PRI, button_color=BORDER,
            command=lambda _: self._apply_filter()
        )
        self.sev_menu.pack(side="left", padx=(0, 8))

        ctk.CTkButton(
            filter_box, text="Filter", font=FONT_H3, fg_color=PRIMARY,
            hover_color=PRIMARY_HOVER, width=70, height=36, corner_radius=8,
            command=self._apply_filter
        ).pack(side="left", padx=4)

        ctk.CTkButton(
            filter_box, text="Reset", font=FONT_BODY, fg_color=BG_CARD,
            border_color=BORDER, border_width=1, text_color=TEXT_PRI, hover_color="#F1F5F9",
            width=65, height=36, corner_radius=8, command=self._reset_filter
        ).pack(side="left", padx=4)

        # Table header
        cols = [("#", 30), ("Bug ID", 70), ("Module", 90), ("Description", 200), ("Severity", 80), ("Status", 85), ("Reported", 85), ("Actions", 65)]
        th = ctk.CTkFrame(table_card, fg_color=BG_CARD_ALT, corner_radius=6, height=34)
        th.grid(row=1, column=0, sticky="ew", padx=14, pady=(0, 4))
        for col_name, w in cols:
            ctk.CTkLabel(th, text=col_name, font=FONT_SMALL_BOLD, text_color=TEXT_SEC, width=w, anchor="w").pack(side="left", padx=4)

        self.table_scroll = ctk.CTkScrollableFrame(table_card, fg_color="transparent")
        self.table_scroll.grid(row=2, column=0, sticky="nsew", padx=10, pady=(0, 10))

        # Bug Details Inspector Card below table
        self.details_card = Card(left_col)
        self.details_card.grid(row=1, column=0, sticky="nsew")
        self._build_details_panel()

        # Right Column: Add / Edit Bug Form Card
        self.form_card = Card(content)
        self.form_card.grid(row=0, column=1, sticky="nsew", padx=(10, 0))
        self.form_card.grid_columnconfigure(0, weight=1)
        self._build_form()

    # ── Bug Details Panel ──────────────────────────────────────────────────────
    def _build_details_panel(self):
        d_header = ctk.CTkFrame(self.details_card, fg_color="transparent")
        d_header.pack(fill="x", padx=16, pady=(12, 6))

        self.d_title_lbl = ctk.CTkLabel(d_header, text="🔍  Bug Details (Select a bug to view details)", font=FONT_H3, text_color=TEXT_PRI)
        self.d_title_lbl.pack(side="left")

        self.d_badge_frame = ctk.CTkFrame(d_header, fg_color="transparent")
        self.d_badge_frame.pack(side="right")

        self.d_body_box = ctk.CTkFrame(self.details_card, fg_color=BG_CARD_ALT, corner_radius=8, border_width=1, border_color=BORDER)
        self.d_body_box.pack(fill="both", expand=True, padx=16, pady=(0, 12))

        self.d_desc_lbl = ctk.CTkLabel(
            self.d_body_box, text="Click on any bug from the list above to view full diagnosis and root cause details.",
            font=FONT_BODY, text_color=TEXT_SEC, wraplength=580, justify="left"
        )
        self.d_desc_lbl.pack(anchor="w", padx=14, pady=10)

    # ── Add / Edit Bug Form ────────────────────────────────────────────────────
    def _build_form(self):
        self.form_title = ctk.CTkLabel(self.form_card, text="Add / Edit Bug", font=FONT_H2, text_color=TEXT_PRI)
        self.form_title.pack(anchor="w", padx=20, pady=(20, 12))

        # Bug ID & Module
        im_row = ctk.CTkFrame(self.form_card, fg_color="transparent")
        im_row.pack(fill="x", padx=20, pady=(0, 10))
        im_row.grid_columnconfigure((0, 1), weight=1)

        b_id = ctk.CTkFrame(im_row, fg_color="transparent")
        b_id.grid(row=0, column=0, sticky="ew", padx=(0, 6))
        ctk.CTkLabel(b_id, text="Bug ID *", font=FONT_SMALL_BOLD, text_color=TEXT_SEC).pack(anchor="w", pady=(0, 2))
        self.id_entry = ctk.CTkEntry(b_id, placeholder_text="e.g. BUG011", height=36, font=FONT_BODY, fg_color=BG_CARD_ALT, border_color=BORDER)
        self.id_entry.pack(fill="x")

        b_mod = ctk.CTkFrame(im_row, fg_color="transparent")
        b_mod.grid(row=0, column=1, sticky="ew", padx=(6, 0))
        ctk.CTkLabel(b_mod, text="Module *", font=FONT_SMALL_BOLD, text_color=TEXT_SEC).pack(anchor="w", pady=(0, 2))
        self.mod_var = ctk.StringVar(value=MODULES[0])
        self.mod_opt = ctk.CTkOptionMenu(
            b_mod, values=MODULES, variable=self.mod_var, height=36, font=FONT_BODY,
            fg_color=BG_CARD_ALT, text_color=TEXT_PRI, button_color=BORDER
        )
        self.mod_opt.pack(fill="x")

        # Severity & Status
        ss_row = ctk.CTkFrame(self.form_card, fg_color="transparent")
        ss_row.pack(fill="x", padx=20, pady=(0, 10))
        ss_row.grid_columnconfigure((0, 1), weight=1)

        b_sev = ctk.CTkFrame(ss_row, fg_color="transparent")
        b_sev.grid(row=0, column=0, sticky="ew", padx=(0, 6))
        ctk.CTkLabel(b_sev, text="Severity *", font=FONT_SMALL_BOLD, text_color=TEXT_SEC).pack(anchor="w", pady=(0, 2))
        self.sev_var = ctk.StringVar(value="High")
        self.sev_opt = ctk.CTkOptionMenu(
            b_sev, values=SEVERITIES, variable=self.sev_var, height=36, font=FONT_BODY,
            fg_color=BG_CARD_ALT, text_color=TEXT_PRI, button_color=BORDER
        )
        self.sev_opt.pack(fill="x")

        b_stat = ctk.CTkFrame(ss_row, fg_color="transparent")
        b_stat.grid(row=0, column=1, sticky="ew", padx=(6, 0))
        ctk.CTkLabel(b_stat, text="Status", font=FONT_SMALL_BOLD, text_color=TEXT_SEC).pack(anchor="w", pady=(0, 2))
        self.status_var = ctk.StringVar(value="Open")
        self.status_opt = ctk.CTkOptionMenu(
            b_stat, values=STATUSES, variable=self.status_var, height=36, font=FONT_BODY,
            fg_color=BG_CARD_ALT, text_color=TEXT_PRI, button_color=BORDER
        )
        self.status_opt.pack(fill="x")

        # Description
        ctk.CTkLabel(self.form_card, text="Description *", font=FONT_SMALL_BOLD, text_color=TEXT_SEC).pack(anchor="w", padx=20, pady=(0, 2))
        self.desc_entry = ctk.CTkEntry(
            self.form_card, placeholder_text="Describe the issue in detail...",
            height=36, font=FONT_BODY, fg_color=BG_CARD_ALT, border_color=BORDER
        )
        self.desc_entry.pack(fill="x", padx=20, pady=(0, 10))

        # Expected vs Actual Behavior
        ctk.CTkLabel(self.form_card, text="Expected Behavior", font=FONT_SMALL_BOLD, text_color=TEXT_SEC).pack(anchor="w", padx=20, pady=(0, 2))
        self.expected_entry = ctk.CTkEntry(
            self.form_card, placeholder_text="What should happen?",
            height=36, font=FONT_BODY, fg_color=BG_CARD_ALT, border_color=BORDER
        )
        self.expected_entry.pack(fill="x", padx=20, pady=(0, 10))

        ctk.CTkLabel(self.form_card, text="Actual Behavior", font=FONT_SMALL_BOLD, text_color=TEXT_SEC).pack(anchor="w", padx=20, pady=(0, 2))
        self.actual_entry = ctk.CTkEntry(
            self.form_card, placeholder_text="What actually happened?",
            height=36, font=FONT_BODY, fg_color=BG_CARD_ALT, border_color=BORDER
        )
        self.actual_entry.pack(fill="x", padx=20, pady=(0, 14))

        # Message label
        self.msg = ctk.CTkLabel(self.form_card, text="", font=FONT_SMALL, text_color=SUCCESS, wraplength=280)
        self.msg.pack(padx=20, pady=(0, 6))

        # Save and Cancel buttons
        btn_box = ctk.CTkFrame(self.form_card, fg_color="transparent")
        btn_box.pack(fill="x", padx=20, pady=(0, 8))
        btn_box.grid_columnconfigure((0, 1), weight=1)

        ctk.CTkButton(
            btn_box, text="Save Bug", font=FONT_H3, fg_color=PRIMARY, hover_color=PRIMARY_HOVER,
            height=40, corner_radius=8, command=self._save
        ).grid(row=0, column=0, sticky="ew", padx=(0, 6))

        ctk.CTkButton(
            btn_box, text="Cancel", font=FONT_BODY, fg_color=BG_CARD, border_color=BORDER, border_width=1,
            text_color=TEXT_PRI, hover_color="#F1F5F9", height=40, corner_radius=8, command=self._clear
        ).grid(row=0, column=1, sticky="ew", padx=(6, 0))

        # Quick Status Update button
        self.update_btn = ctk.CTkButton(
            self.form_card, text="🔄 Update Status", font=FONT_SMALL_BOLD,
            fg_color=INFO, hover_color="#2563EB", height=34, corner_radius=8,
            command=self._update_status
        )
        self.update_btn.pack(fill="x", padx=20, pady=(2, 6))
        self.update_btn.configure(state="disabled")

        # Delete button
        self.del_btn = ctk.CTkButton(
            self.form_card, text="🗑 Delete Selected Bug", font=FONT_SMALL_BOLD,
            fg_color=DANGER, hover_color="#B91C1C", height=34, corner_radius=8,
            command=self._delete
        )
        self.del_btn.pack(fill="x", padx=20, pady=(0, 20))
        self.del_btn.configure(state="disabled")

    # ── Operations ─────────────────────────────────────────────────────────────
    def _load(self):
        self._all_bugs = get_all_bugs()
        self._render_stats()
        self._render_table(self._all_bugs)

    def _render_stats(self):
        for w in self.stats_row.winfo_children():
            w.destroy()

        total = len(self._all_bugs)
        open_cnt = sum(1 for b in self._all_bugs if b["status"] == "Open")
        in_prog = sum(1 for b in self._all_bugs if b["status"] == "In Progress")
        fixed = sum(1 for b in self._all_bugs if b["status"] in ["Fixed", "Closed"])

        cards = [
            ("Total Defects", str(total), "🐛", "+100% logged", PRIMARY, PRIMARY_LIGHT),
            ("Open Issues", str(open_cnt), "⏳", f"{(open_cnt/total*100) if total else 0:.0f}% unresolved", DANGER, DANGER_BG),
            ("In Progress", str(in_prog), "🔧", "Under fix", WARNING, WARNING_BG),
            ("Resolved / Fixed", str(fixed), "✅", "Poka-Yoke resolved", SUCCESS, SUCCESS_BG),
        ]

        for i, (title, val, icon, trend, col, bg) in enumerate(cards):
            card = StatCard(self.stats_row, title=title, value=val, icon=icon, trend_text=trend,
                            trend_color=col, accent_color=col, icon_bg=bg)
            card.grid(row=0, column=i, padx=6, sticky="ew")

    def _render_table(self, bugs):
        for w in self.table_scroll.winfo_children():
            w.destroy()

        if not bugs:
            ctk.CTkLabel(self.table_scroll, text="No defects found matching filter.", font=FONT_BODY, text_color=TEXT_SEC).pack(pady=40)
            return

        sev_colors = {"High": (DANGER, DANGER_BG), "Medium": (WARNING, WARNING_BG), "Low": (SUCCESS, SUCCESS_BG)}
        stat_colors = {"Open": (DANGER, DANGER_BG), "In Progress": (WARNING, WARNING_BG), "Fixed": (SUCCESS, SUCCESS_BG), "Closed": (TEXT_SEC, BG_CARD_ALT)}

        for idx, bug in enumerate(bugs):
            row_bg = BG_CARD if idx % 2 == 0 else BG_CARD_ALT
            row = ctk.CTkFrame(self.table_scroll, fg_color=row_bg, corner_radius=6, height=38)
            row.pack(fill="x", pady=2)
            row.pack_propagate(False)

            ctk.CTkLabel(row, text=str(idx + 1), font=FONT_SMALL, text_color=TEXT_SEC, width=30, anchor="w").pack(side="left", padx=4)
            ctk.CTkLabel(row, text=bug["bug_id"], font=FONT_SMALL_BOLD, text_color=PRIMARY, width=70, anchor="w").pack(side="left", padx=4)
            ctk.CTkLabel(row, text=bug["module"], font=FONT_SMALL, text_color=TEXT_SEC, width=90, anchor="w").pack(side="left", padx=4)
            ctk.CTkLabel(row, text=bug["description"][:28] + ("…" if len(bug["description"]) > 28 else ""),
                         font=FONT_SMALL, text_color=TEXT_PRI, width=200, anchor="w").pack(side="left", padx=4)

            # Severity badge
            s_col, s_bg = sev_colors.get(bug["severity"], (TEXT_SEC, BG_CARD_ALT))
            sb_frame = ctk.CTkFrame(row, fg_color="transparent", width=80)
            sb_frame.pack(side="left", padx=4)
            Badge(sb_frame, text=bug["severity"], fg_color=s_bg, text_color=s_col).pack(anchor="w")

            # Status badge
            st_col, st_bg = stat_colors.get(bug["status"], (TEXT_SEC, BG_CARD_ALT))
            stb_frame = ctk.CTkFrame(row, fg_color="transparent", width=85)
            stb_frame.pack(side="left", padx=4)
            Badge(stb_frame, text=bug["status"], fg_color=st_bg, text_color=st_col).pack(anchor="w")

            ctk.CTkLabel(row, text=bug["reported_at"][:10], font=FONT_TINY, text_color=TEXT_SEC, width=85, anchor="w").pack(side="left", padx=4)

            # Actions
            act_box = ctk.CTkFrame(row, fg_color="transparent", width=65)
            act_box.pack(side="left", padx=4)

            edit_btn = ctk.CTkButton(
                act_box, text="✏️", width=26, height=26, font=FONT_TINY,
                fg_color=PRIMARY_LIGHT, text_color=PRIMARY, hover_color="#CBEEDB", corner_radius=6,
                command=lambda b=bug: self._select_bug(b)
            )
            edit_btn.pack(side="left", padx=2)

            del_btn = ctk.CTkButton(
                act_box, text="🗑", width=26, height=26, font=FONT_TINY,
                fg_color=DANGER_BG, text_color=DANGER, hover_color="#FCA5A5", corner_radius=6,
                command=lambda b=bug: self._confirm_delete(b)
            )
            del_btn.pack(side="left", padx=2)

            row.bind("<Button-1>", lambda e, b=bug: self._select_bug(b))

    def _select_bug(self, bug):
        self._selected_bug = bug
        self.form_title.configure(text=f"Edit Bug: {bug['bug_id']}")
        self.id_entry.delete(0, "end"); self.id_entry.insert(0, bug["bug_id"])
        self.mod_var.set(bug["module"])
        self.desc_entry.delete(0, "end"); self.desc_entry.insert(0, bug["description"])
        self.sev_var.set(bug["severity"])
        self.status_var.set(bug["status"])
        self.update_btn.configure(state="normal")
        self.del_btn.configure(state="normal")
        self.msg.configure(text=f"Editing: {bug['bug_id']}", text_color=PRIMARY)

        # Update details inspector
        self.d_title_lbl.configure(text=f"📌 {bug['bug_id']} – {bug['module']} Module")
        for w in self.d_badge_frame.winfo_children():
            w.destroy()
        Badge(self.d_badge_frame, text=bug["severity"], fg_color=DANGER_BG, text_color=DANGER).pack(side="left", padx=2)
        Badge(self.d_badge_frame, text=bug["status"], fg_color=SUCCESS_BG, text_color=SUCCESS).pack(side="left", padx=2)

        self.d_desc_lbl.configure(
            text=f"Description:\n{bug['description']}\n\nReported: {bug['reported_at'][:19]}   |   Resolution Target: Q09 Poka-Yoke System"
        )

    def _start_add_new(self):
        self._clear()
        # Suggest new ID
        next_id = f"BUG{len(self._all_bugs) + 1:03d}"
        self.id_entry.insert(0, next_id)
        self.desc_entry.focus()

    def _save(self):
        bug_id = self.id_entry.get().strip()
        module = self.mod_var.get()
        desc = self.desc_entry.get().strip()
        sev = self.sev_var.get()
        status = self.status_var.get()

        if not bug_id or not desc:
            self.msg.configure(text="Bug ID and Description are required.", text_color=DANGER)
            return

        ok, msg = add_bug(bug_id, module, desc, sev, status)
        self.msg.configure(text=msg, text_color=SUCCESS if ok else DANGER)
        if ok:
            self._clear()
            self._load()

    def _update_status(self):
        if not self._selected_bug:
            return
        new_status = self.status_var.get()
        ok, msg = update_bug_status(self._selected_bug["bug_id"], new_status)
        self.msg.configure(text=msg, text_color=SUCCESS if ok else DANGER)
        if ok:
            self._clear()
            self._load()

    def _delete(self):
        if not self._selected_bug:
            return
        if mb.askyesno("Confirm Delete", f"Delete {self._selected_bug['bug_id']}?"):
            ok, msg = delete_bug(self._selected_bug["bug_id"])
            self.msg.configure(text=msg, text_color=SUCCESS if ok else DANGER)
            if ok:
                self._clear()
                self._load()

    def _confirm_delete(self, bug):
        if mb.askyesno("Confirm Delete", f"Delete {bug['bug_id']}?"):
            ok, msg = delete_bug(bug["bug_id"])
            if ok:
                self._clear()
                self._load()

    def _clear(self):
        self._selected_bug = None
        self.form_title.configure(text="Add / Edit Bug")
        self.id_entry.delete(0, "end")
        self.desc_entry.delete(0, "end")
        self.expected_entry.delete(0, "end")
        self.actual_entry.delete(0, "end")
        self.update_btn.configure(state="disabled")
        self.del_btn.configure(state="disabled")
        self.msg.configure(text="")

    def _apply_filter(self):
        q = self.search_bar.get().strip().lower()
        mod = self.mod_filter_var.get()
        sev = self.sev_filter_var.get()

        res = self._all_bugs
        if mod != "All Modules":
            res = [b for b in res if b["module"] == mod]
        if sev != "All Severity":
            res = [b for b in res if b["severity"] == sev]
        if q:
            res = [
                b for b in res
                if q in b["bug_id"].lower() or q in b["description"].lower() or q in b["module"].lower()
            ]
        self._render_table(res)

    def _reset_filter(self):
        self.search_bar.set("")
        self.mod_filter_var.set("All Modules")
        self.sev_filter_var.set("All Severity")
        self._render_table(self._all_bugs)
