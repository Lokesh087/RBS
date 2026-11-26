# gui/components.py – Reusable UI Components for Spice Garden
import customtkinter as ctk
from gui.theme import *


class Card(ctk.CTkFrame):
    """Clean white card with subtle border and rounded corners."""
    def __init__(self, master, fg_color=BG_CARD, border_color=BORDER, border_width=1, corner_radius=12, **kwargs):
        super().__init__(
            master,
            fg_color=fg_color,
            border_color=border_color,
            border_width=border_width,
            corner_radius=corner_radius,
            **kwargs
        )


class PageHeader(ctk.CTkFrame):
    """Standard page header with title, subtitle, breadcrumb, and optional action button."""
    def __init__(self, master, title: str, subtitle: str = "", breadcrumbs: list[str] = None,
                 action_text: str = None, action_cmd=None, action_icon: str = "",
                 action_color=PRIMARY, action_hover=PRIMARY_HOVER, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=0)

        # Left: Title + Subtitle
        left_box = ctk.CTkFrame(self, fg_color="transparent")
        left_box.grid(row=0, column=0, sticky="w", pady=4)

        title_lbl = ctk.CTkLabel(left_box, text=title, font=FONT_TITLE, text_color=TEXT_PRI)
        title_lbl.pack(anchor="w")

        if subtitle:
            sub_lbl = ctk.CTkLabel(left_box, text=subtitle, font=FONT_BODY, text_color=TEXT_SEC)
            sub_lbl.pack(anchor="w", pady=(2, 0))

        # Right: Breadcrumb & Action button
        right_box = ctk.CTkFrame(self, fg_color="transparent")
        right_box.grid(row=0, column=1, sticky="e", pady=4)

        if breadcrumbs:
            bc_text = "  ›  ".join(breadcrumbs)
            bc_frame = ctk.CTkFrame(right_box, fg_color=BG_CARD, border_color=BORDER, border_width=1, corner_radius=8)
            bc_frame.pack(side="top", anchor="e", pady=(0, 6), padx=(0, 2))
            ctk.CTkLabel(bc_frame, text=f"🏠  {bc_text}", font=FONT_SMALL, text_color=TEXT_SEC).pack(padx=10, pady=4)

        if action_text and action_cmd:
            btn_text = f"{action_icon} {action_text}".strip() if action_icon else action_text
            self.action_btn = ctk.CTkButton(
                right_box,
                text=btn_text,
                font=FONT_H3,
                fg_color=action_color,
                hover_color=action_hover,
                text_color="white",
                height=36,
                corner_radius=8,
                command=action_cmd,
            )
            self.action_btn.pack(side="top", anchor="e", padx=(0, 2))


class StatCard(Card):
    """Metric overview card with icon pill, large value, title, and trend badge."""
    def __init__(self, master, title: str, value: str, icon: str = "📊",
                 trend_text: str = "", trend_color=SUCCESS,
                 accent_color=PRIMARY, icon_bg=PRIMARY_LIGHT, **kwargs):
        super().__init__(master, **kwargs)
        self.grid_columnconfigure(1, weight=1)

        # Icon container
        icon_box = ctk.CTkFrame(self, width=48, height=48, corner_radius=10, fg_color=icon_bg)
        icon_box.grid(row=0, column=0, rowspan=2, padx=(16, 12), pady=16)
        icon_box.pack_propagate(False)
        ctk.CTkLabel(icon_box, text=icon, font=("Segoe UI", 22)).place(relx=0.5, rely=0.5, anchor="center")

        # Title & Value
        info_box = ctk.CTkFrame(self, fg_color="transparent")
        info_box.grid(row=0, column=1, sticky="w", padx=(0, 16), pady=(16, 4))
        ctk.CTkLabel(info_box, text=title, font=FONT_SMALL_BOLD, text_color=TEXT_SEC).pack(anchor="w")
        ctk.CTkLabel(info_box, text=value, font=("Segoe UI", 20, "bold"), text_color=TEXT_PRI).pack(anchor="w")

        # Trend / Subtitle
        if trend_text:
            trend_lbl = ctk.CTkLabel(
                self,
                text=trend_text,
                font=FONT_TINY,
                text_color=trend_color,
            )
            trend_lbl.grid(row=1, column=1, sticky="w", padx=(0, 16), pady=(0, 16))


class Badge(ctk.CTkFrame):
    """Pill badge for status indicators."""
    def __init__(self, master, text: str, fg_color=PRIMARY_LIGHT, text_color=PRIMARY, corner_radius=6, **kwargs):
        super().__init__(master, fg_color=fg_color, corner_radius=corner_radius, **kwargs)
        lbl = ctk.CTkLabel(self, text=text, font=FONT_TINY, text_color=text_color)
        lbl.pack(padx=8, pady=3)


class SearchBar(ctk.CTkFrame):
    """Standardized search bar with icon."""
    def __init__(self, master, placeholder="Search...", command=None, width=280, **kwargs):
        super().__init__(master, fg_color=BG_CARD, border_color=BORDER, border_width=1, corner_radius=8, **kwargs)
        self.command = command

        ctk.CTkLabel(self, text="🔍", font=FONT_SMALL, text_color=TEXT_SEC).pack(side="left", padx=(10, 4))
        self.entry = ctk.CTkEntry(
            self,
            placeholder_text=placeholder,
            width=width - 40,
            height=34,
            fg_color="transparent",
            border_width=0,
            font=FONT_BODY,
            text_color=TEXT_PRI
        )
        self.entry.pack(side="left", fill="x", expand=True, padx=(0, 8), pady=2)
        if command:
            self.entry.bind("<Return>", lambda e: command(self.entry.get()))

    def get(self):
        return self.entry.get()

    def set(self, val):
        self.entry.delete(0, "end")
        self.entry.insert(0, val)
