# gui/main_window.py – Main Application Shell for Spice Garden
import os
import customtkinter as ctk
from PIL import Image

from gui.theme import *
from gui.pages.dashboard_page import DashboardPage
from gui.pages.menu_page import MenuPage
from gui.pages.customers_page import CustomersPage
from gui.pages.orders_page import OrdersPage
from gui.pages.billing_page import BillingPage
from gui.pages.billing_history_page import BillingHistoryPage
from gui.pages.settings_page import SettingsPage
from gui.pages.activity_page import ActivityPage
from gui.pages.bugs_page import BugsPage
from gui.pages.reports_page import ReportsPage
from gui.pages.logs_page import LogsPage
from gui.pages.customer_portal_page import CustomerPortalPage, SupplierPortalPage, SupplierQualityPage
from gui.pages.inventory_page import InventoryPage
from gui.pages.user_accounts_page import UserAccountsPage

PAGE_MAP = {
    "dashboard":       DashboardPage,
    "menu":            MenuPage,
    "orders":          OrdersPage,
    "billing":         BillingPage,
    "billing_history": BillingHistoryPage,
    "customers":       CustomersPage,
    "settings":        SettingsPage,
    "activity":        ActivityPage,
    "bugs":            BugsPage,
    "reports":         ReportsPage,
    "logs":            LogsPage,
    "customer_portal": CustomerPortalPage,
    "supplier_portal": SupplierPortalPage,
    "supplier_quality": SupplierQualityPage,
    "inventory": InventoryPage,
    "user_accounts": UserAccountsPage,
}

ROLE_NAV = {
    "admin": [key for _, _, key in NAV_ITEMS] + ["supplier_quality", "user_accounts"],
    "developer": [key for _, _, key in NAV_ITEMS] + ["supplier_quality"],
    "owner": [key for _, _, key in NAV_ITEMS if key != "logs"] + ["supplier_quality"],
    "manager": ["dashboard", "menu", "orders", "inventory", "billing", "billing_history", "customers", "settings", "activity", "bugs", "reports", "supplier_quality"],
    "counter": ["dashboard", "orders", "billing", "billing_history"],
    "chef": ["inventory"],
    "waiter": ["menu", "orders"],
    "customer": ["customer_portal"],
    "supplier": ["supplier_portal"],
}

EXTRA_NAV_ITEMS = [
    ("Login Accounts", "🔐", "user_accounts"),
    ("My Orders & Feedback", "👤", "customer_portal"),
    ("Supplier Feedback", "🚚", "supplier_portal"),
    ("Supplier Quality", "📦", "supplier_quality"),
]


class MainWindow(ctk.CTkFrame):
    def __init__(self, master, user: dict):
        super().__init__(master, fg_color=BG_PAGE)
        self.user = user
        self._pages: dict[str, ctk.CTkFrame] = {}
        self._nav_buttons: dict[str, ctk.CTkButton] = {}
        self._sidebar_collapsed = False
        self._dark_theme = False
        self._banner_image = None
        self._logo_image = None
        self._build()
        allowed = ROLE_NAV.get(self.user.get("role", ""), [])
        self._show_page(allowed[0] if allowed else "dashboard")
        self.after(15_000, self._check_account_access)

    # ── Shell Layout ───────────────────────────────────────────────────────────
    def _build(self):
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(1, weight=1)

        # 1. Left Sidebar
        self.sidebar = ctk.CTkFrame(self, fg_color=BG_SIDEBAR, width=240, corner_radius=0)
        self.sidebar.grid(row=0, column=0, rowspan=2, sticky="nsew")
        self.sidebar.grid_propagate(False)
        self._build_sidebar()

        # 2. Top Navigation Bar
        self.topbar = ctk.CTkFrame(self, fg_color=BG_CARD, height=64, corner_radius=0,
                                   border_width=1, border_color=BORDER)
        self.topbar.grid(row=0, column=1, sticky="ew")
        self.topbar.grid_propagate(False)
        self._build_topbar()

        # 3. Main Content Area
        self.content = ctk.CTkFrame(self, fg_color=BG_PAGE, corner_radius=0)
        self.content.grid(row=1, column=1, sticky="nsew")
        self.content.grid_columnconfigure(0, weight=1)
        self.content.grid_rowconfigure(0, weight=1)

    # ── Top Navigation Bar ─────────────────────────────────────────────────────
    def _build_topbar(self):
        self.topbar.grid_columnconfigure(1, weight=1)

        # Left: Collapse toggle button
        toggle_btn = ctk.CTkButton(
            self.topbar, text="☰", width=38, height=38, font=("Segoe UI", 16),
            fg_color="transparent", hover_color="#F1F5F9", text_color=TEXT_PRI,
            corner_radius=8, command=self._toggle_sidebar
        )
        toggle_btn.pack(side="left", padx=(16, 12), pady=12)

        # Search Bar
        role = self.user.get("role", "")
        if role not in ("customer", "supplier", "chef"):
            search_frame = ctk.CTkFrame(self.topbar, fg_color="#F8FAFC", border_color=BORDER,
                                       border_width=1, corner_radius=8, width=380, height=38)
            search_frame.pack(side="left", padx=8, pady=12)
            search_frame.pack_propagate(False)
            ctk.CTkLabel(search_frame, text="🔍", font=FONT_SMALL, text_color=TEXT_SEC).pack(side="left", padx=10)
            self.global_search = ctk.CTkEntry(
                search_frame, placeholder_text="Search menu items, orders, customers...",
                font=FONT_BODY, fg_color="transparent", border_width=0, text_color=TEXT_PRI
            )
            self.global_search.pack(side="left", fill="both", expand=True, padx=(0, 8))
            self.global_search.bind("<Return>", self._handle_global_search)

        # Right: Quick actions, notifications, user avatar
        right_box = ctk.CTkFrame(self.topbar, fg_color="transparent")
        right_box.pack(side="right", padx=16, pady=12)

        # Theme toggle (Sun / Moon)
        self.theme_btn = ctk.CTkButton(
            right_box, text="☀️", width=36, height=36, font=("Segoe UI", 14),
            fg_color="transparent", hover_color="#F1F5F9", text_color=TEXT_PRI,
            corner_radius=8, command=self._toggle_theme
        )
        self.theme_btn.pack(side="left", padx=4)

        ctk.CTkFrame(right_box, width=1, height=24, fg_color=BORDER).pack(side="left", padx=12)

        # User profile badge
        user_chip = ctk.CTkFrame(right_box, fg_color="transparent")
        user_chip.pack(side="left", padx=4)

        # Avatar circle
        avatar = ctk.CTkFrame(user_chip, width=32, height=32, corner_radius=16, fg_color=PRIMARY_LIGHT)
        avatar.pack(side="left", padx=(0, 8))
        avatar.pack_propagate(False)
        ctk.CTkLabel(avatar, text="👤", font=FONT_SMALL).place(relx=0.5, rely=0.5, anchor="center")

        u_col = ctk.CTkFrame(user_chip, fg_color="transparent")
        u_col.pack(side="left")
        uname = self.user.get("username", "Admin").capitalize()
        ctk.CTkLabel(u_col, text=uname, font=FONT_SMALL_BOLD, text_color=TEXT_PRI).pack(anchor="w")
        ctk.CTkLabel(u_col, text=self.user.get("role", "staff").title(), font=FONT_TINY, text_color=TEXT_SEC).pack(anchor="w")

    # ── Sidebar ────────────────────────────────────────────────────────────────
    def _build_sidebar(self):
        # 1. Logo area
        logo_frame = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        logo_frame.pack(fill="x", pady=(20, 10), padx=16)

        logo_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "assets", "logo.png")
        if os.path.exists(logo_path):
            try:
                pil_logo = Image.open(logo_path).resize((36, 32))
                self._logo_image = ctk.CTkImage(light_image=pil_logo, dark_image=pil_logo, size=(36, 32))
                ctk.CTkLabel(logo_frame, text="", image=self._logo_image).pack(side="left", padx=(0, 10))
            except Exception:
                ctk.CTkLabel(logo_frame, text="👨‍🍳", font=("Segoe UI", 26)).pack(side="left", padx=(0, 10))
        else:
            ctk.CTkLabel(logo_frame, text="👨‍🍳", font=("Segoe UI", 26)).pack(side="left", padx=(0, 10))

        title_box = ctk.CTkFrame(logo_frame, fg_color="transparent")
        title_box.pack(side="left")
        ctk.CTkLabel(title_box, text="Spice Garden", font=("Segoe UI", 15, "bold"), text_color="white").pack(anchor="w")
        ctk.CTkLabel(title_box, text="Restaurant Billing System", font=FONT_TINY, text_color=SIDEBAR_TEXT).pack(anchor="w")

        # Divider
        ctk.CTkFrame(self.sidebar, height=1, fg_color="#0D5F47").pack(fill="x", padx=16, pady=(10, 12))

        # 2. Scrollable Nav Items list
        nav_scroll = ctk.CTkScrollableFrame(self.sidebar, fg_color="transparent")
        nav_scroll.pack(fill="both", expand=True, padx=8, pady=0)

        role = self.user.get("role", "")
        all_nav = NAV_ITEMS + EXTRA_NAV_ITEMS
        for label, icon, key in all_nav:
            if key not in ROLE_NAV.get(role, []):
                continue
            btn = ctk.CTkButton(
                nav_scroll,
                text=f"  {icon}   {label}",
                anchor="w",
                height=38,
                font=FONT_BODY,
                fg_color="transparent",
                hover_color=SIDEBAR_HOVER,
                text_color=SIDEBAR_TEXT,
                corner_radius=8,
                command=lambda k=key: self._show_page(k),
            )
            btn.pack(fill="x", pady=2)
            self._nav_buttons[key] = btn

        # 3. Bottom Banner Card: "Good Food Good Mood"
        banner_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "assets", "sidebar_banner.png")
        if os.path.exists(banner_path):
            try:
                pil_banner = Image.open(banner_path).resize((208, 120))
                self._banner_image = ctk.CTkImage(light_image=pil_banner, dark_image=pil_banner, size=(208, 120))
                banner_lbl = ctk.CTkLabel(self.sidebar, text="", image=self._banner_image)
                banner_lbl.pack(padx=16, pady=(6, 8))
            except Exception:
                pass

        # 4. Logout button
        logout_box = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        logout_box.pack(fill="x", padx=16, pady=(0, 14))

        ctk.CTkButton(
            logout_box, text="🚪  Logout", height=32, font=FONT_SMALL_BOLD,
            fg_color="#0A5C47", hover_color=DANGER, text_color="white",
            corner_radius=8, command=self._logout
        ).pack(fill="x")

    # ── Page Navigation ────────────────────────────────────────────────────────
    def _show_page(self, key: str):
        if key not in ROLE_NAV.get(self.user.get("role", ""), []):
            return
        # Update button highlights
        for k, btn in self._nav_buttons.items():
            if k == key:
                btn.configure(
                    fg_color=SIDEBAR_ACTIVE,
                    text_color=SIDEBAR_TEXT_ACTIVE,
                    font=FONT_BODY_BOLD,
                )
            else:
                btn.configure(
                    fg_color="transparent",
                    text_color=SIDEBAR_TEXT,
                    font=FONT_BODY,
                )

        # Lazy load page
        if key not in self._pages:
            PageClass = PAGE_MAP.get(key)
            if PageClass is None:
                return
            if key == "dashboard":
                page = PageClass(self.content, user=self.user)
            elif key in ("customer_portal", "supplier_portal", "user_accounts"):
                page = PageClass(self.content, user=self.user)
            else:
                page = PageClass(self.content)
            page.grid(row=0, column=0, sticky="nsew")
            self._pages[key] = page

        # Bring selected to front
        for k, page in self._pages.items():
            if k == key:
                page.lift()
                # Refresh page if it provides refresh/load
                for refresh_method in ["_refresh", "_load_items", "_load", "_load_bills", "_load_activities", "_load_orders", "_load_reports"]:
                    if hasattr(page, refresh_method):
                        try:
                            getattr(page, refresh_method)()
                        except Exception:
                            pass
                        break

    def _toggle_sidebar(self):
        self._sidebar_collapsed = not self._sidebar_collapsed
        if self._sidebar_collapsed:
            self.sidebar.configure(width=68)
            for btn in self._nav_buttons.values():
                btn.configure(text=btn.cget("text").split()[0])
        else:
            self.sidebar.configure(width=240)
            for (label, icon, key) in NAV_ITEMS + EXTRA_NAV_ITEMS:
                if key in self._nav_buttons:
                    self._nav_buttons[key].configure(text=f"  {icon}   {label}")

    def _toggle_theme(self):
        self._dark_theme = not self._dark_theme
        if self._dark_theme:
            ctk.set_appearance_mode("dark")
            self.theme_btn.configure(text="🌙")
        else:
            ctk.set_appearance_mode("light")
            self.theme_btn.configure(text="☀️")

    def _handle_global_search(self, event=None):
        query = self.global_search.get().strip().lower()
        if not query:
            return
        # Navigate to menu or orders if matching
        if any(w in query for w in ["menu", "food", "item", "dish", "price"]):
            self._show_page("menu")
        elif any(w in query for w in ["order", "table", "dine"]):
            self._show_page("orders")
        elif any(w in query for w in ["bill", "invoice", "receipt"]):
            self._show_page("billing")
        elif any(w in query for w in ["cust", "phone", "client"]):
            self._show_page("customers")
        elif any(w in query for w in ["bug", "defect", "issue"]):
            self._show_page("bugs")
        elif any(w in query for w in ["log", "error"]):
            self._show_page("logs")

    def _logout(self):
        """Return to login screen."""
        from gui.login_page import LoginPage
        master = self.master
        for widget in master.winfo_children():
            widget.destroy()
        from app import _launch_main
        login = LoginPage(master, on_login_success=lambda u: _launch_main(master, u))
        login.pack(fill="both", expand=True)

    def _check_account_access(self):
        """Enforce admin-side deactivation and password/role revocation in desktop sessions."""
        from database.db import get_connection
        from quality.error_logger import log_error
        try:
            conn = get_connection()
            row = conn.execute(
                "SELECT is_active, session_version FROM users WHERE id=?",
                (self.user.get("id"),),
            ).fetchone()
            conn.close()
            if not row or not row["is_active"] or row["session_version"] != self.user.get("session_version", 0):
                self._logout()
                return
        except Exception as exc:
            log_error("Desktop Auth", "Unable to refresh account access state", str(exc))
        if self.winfo_exists():
            self.after(15_000, self._check_account_access)
