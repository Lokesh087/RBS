# gui/login_page.py – Modern Split-Screen Login Page for Spice Garden
import os
import tkinter as tk
import customtkinter as ctk
from PIL import Image
import hmac
from werkzeug.security import check_password_hash, generate_password_hash

from gui.theme import *
from database.db import get_connection
from quality.validator import validate_login, ValidationError
from quality.error_logger import log_info, log_error


class LoginPage(ctk.CTkFrame):
    def __init__(self, master, on_login_success):
        super().__init__(master, fg_color=BG_PAGE)
        self.on_login_success = on_login_success
        self._show_password = False
        self._bg_image = None
        self._logo_image = None
        self._build()

    def _build(self):
        # 2-column grid: left hero visual (weight 55), right login card (weight 45)
        self.grid_columnconfigure(0, weight=55)
        self.grid_columnconfigure(1, weight=45)
        self.grid_rowconfigure(0, weight=1)

        self._build_left_hero()
        self._build_right_form()

    # ── Left Hero Section ──────────────────────────────────────────────────────
    def _build_left_hero(self):
        left_container = ctk.CTkFrame(self, fg_color="#0D1F16", corner_radius=0)
        left_container.grid(row=0, column=0, sticky="nsew")
        left_container.grid_rowconfigure(0, weight=1)
        left_container.grid_columnconfigure(0, weight=1)

        # Background restaurant photo if available
        bg_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "assets", "login_bg.png")
        if os.path.exists(bg_path):
            try:
                pil_img = Image.open(bg_path)
                self._bg_image = ctk.CTkImage(light_image=pil_img, dark_image=pil_img, size=(720, 800))
                bg_label = ctk.CTkLabel(left_container, text="", image=self._bg_image)
                bg_label.place(relx=0, rely=0, relwidth=1, relheight=1)
            except Exception:
                pass

        # Content overlay with dark gradient tint
        overlay = ctk.CTkFrame(left_container, fg_color=("#071E14", "#071E14"), corner_radius=0)
        # Using a slight alpha-like effect or dark frame
        content_box = ctk.CTkFrame(left_container, fg_color="#06281C", corner_radius=16,
                                  border_width=1, border_color="#104E38")
        content_box.place(relx=0.08, rely=0.1, relwidth=0.84, relheight=0.8)

        # Branding
        brand_row = ctk.CTkFrame(content_box, fg_color="transparent")
        brand_row.pack(anchor="w", padx=36, pady=(36, 20))

        ctk.CTkLabel(brand_row, text="🍽", font=("Segoe UI", 36)).pack(side="left", padx=(0, 12))
        title_box = ctk.CTkFrame(brand_row, fg_color="transparent")
        title_box.pack(side="left")
        ctk.CTkLabel(title_box, text="Spice Garden", font=("Segoe UI", 22, "bold"),
                     text_color="white").pack(anchor="w")
        ctk.CTkLabel(title_box, text="Restaurant Billing System", font=FONT_SMALL,
                     text_color=ACCENT_GREEN).pack(anchor="w")

        # Green accent bar
        accent_bar = ctk.CTkFrame(content_box, width=50, height=4, fg_color=ACCENT_GREEN, corner_radius=2)
        accent_bar.pack(anchor="w", padx=36, pady=(0, 24))

        # Headline
        ctk.CTkLabel(
            content_box,
            text="Good Food\nBrings People Together",
            font=("Segoe UI", 28, "bold"),
            text_color="white",
            justify="left"
        ).pack(anchor="w", padx=36, pady=(0, 12))

        # Description
        ctk.CTkLabel(
            content_box,
            text="Manage your restaurant business efficiently\nwith a simple, fast and reliable billing system.",
            font=FONT_BODY,
            text_color="#C2D6CE",
            justify="left"
        ).pack(anchor="w", padx=36, pady=(0, 36))

        # 4 Compact Feature Badges
        features_grid = ctk.CTkFrame(content_box, fg_color="transparent")
        features_grid.pack(anchor="w", padx=36, pady=(0, 20), fill="x")
        features_grid.grid_columnconfigure((0, 1), weight=1)

        features = [
            ("🍽", "Easy Billing", "Fast & Accurate"),
            ("📊", "Sales Reports", "Track Growth"),
            ("👥", "Customer Management", "Build Loyalty"),
            ("🛡", "Secure & Reliable", "Your Data Safe"),
        ]

        for i, (f_icon, f_title, f_desc) in enumerate(features):
            row_idx = i // 2
            col_idx = i % 2
            card = ctk.CTkFrame(features_grid, fg_color="#0B3728", corner_radius=10,
                                border_width=1, border_color="#18563E")
            card.grid(row=row_idx, column=col_idx, padx=6, pady=6, sticky="ew")

            inner = ctk.CTkFrame(card, fg_color="transparent")
            inner.pack(padx=12, pady=10, fill="x")
            ctk.CTkLabel(inner, text=f_icon, font=("Segoe UI", 20)).pack(side="left", padx=(0, 8))
            text_col = ctk.CTkFrame(inner, fg_color="transparent")
            text_col.pack(side="left", fill="x")
            ctk.CTkLabel(text_col, text=f_title, font=FONT_SMALL_BOLD, text_color="white").pack(anchor="w")
            ctk.CTkLabel(text_col, text=f_desc, font=FONT_TINY, text_color="#A3C7B9").pack(anchor="w")

        # Bottom Q09 badge
        tqm_pill = ctk.CTkLabel(
            content_box,
            text="  TQM Project • Q09: Defect Reduction & Continuous Quality  ",
            font=FONT_TINY,
            text_color="#89BBA7",
            fg_color="#072217",
            corner_radius=6
        )
        tqm_pill.pack(side="bottom", anchor="w", padx=36, pady=24)

    # ── Right Form Section ─────────────────────────────────────────────────────
    def _build_right_form(self):
        right_container = ctk.CTkFrame(self, fg_color=BG_PAGE, corner_radius=0)
        right_container.grid(row=0, column=1, sticky="nsew", padx=40, pady=30)
        right_container.grid_rowconfigure(0, weight=1)
        right_container.grid_columnconfigure(0, weight=1)

        card = ctk.CTkFrame(right_container, fg_color=BG_CARD, corner_radius=16,
                            border_width=1, border_color=BORDER, width=420)
        card.place(relx=0.5, rely=0.5, anchor="center")

        # Chef Hat Icon / Logo
        logo_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "assets", "logo.png")
        if os.path.exists(logo_path):
            try:
                pil_logo = Image.open(logo_path).resize((64, 55))
                self._logo_image = ctk.CTkImage(light_image=pil_logo, dark_image=pil_logo, size=(64, 55))
                ctk.CTkLabel(card, text="", image=self._logo_image).pack(pady=(28, 4))
            except Exception:
                ctk.CTkLabel(card, text="👨‍🍳", font=("Segoe UI", 42)).pack(pady=(28, 4))
        else:
            ctk.CTkLabel(card, text="👨‍🍳", font=("Segoe UI", 42)).pack(pady=(28, 4))

        ctk.CTkLabel(card, text="Spice Garden", font=("Segoe UI", 22, "bold"),
                     text_color=PRIMARY).pack()
        ctk.CTkLabel(card, text="Restaurant Billing System", font=FONT_SMALL,
                     text_color=TEXT_SEC).pack(pady=(2, 6))

        # Subtle divider with leaf
        div_frame = ctk.CTkFrame(card, fg_color="transparent")
        div_frame.pack(fill="x", padx=40, pady=(6, 16))
        ctk.CTkFrame(div_frame, height=1, fg_color=BORDER).pack(side="left", fill="x", expand=True)
        ctk.CTkLabel(div_frame, text=" 🌿 ", font=FONT_TINY, text_color=PRIMARY).pack(side="left")
        ctk.CTkFrame(div_frame, height=1, fg_color=BORDER).pack(side="left", fill="x", expand=True)

        ctk.CTkLabel(card, text="Login to your account", font=FONT_BODY_BOLD,
                     text_color=TEXT_PRI).pack(pady=(0, 16))

        # Username Field
        field_box1 = ctk.CTkFrame(card, fg_color="transparent")
        field_box1.pack(fill="x", padx=40, pady=(0, 12))
        ctk.CTkLabel(field_box1, text="Username", font=FONT_SMALL_BOLD,
                     text_color=TEXT_PRI).pack(anchor="w", pady=(0, 4))

        u_entry_box = ctk.CTkFrame(field_box1, fg_color="#F8FAFC", border_color=BORDER,
                                   border_width=1, corner_radius=8, height=42)
        u_entry_box.pack(fill="x")
        u_entry_box.pack_propagate(False)
        ctk.CTkLabel(u_entry_box, text="👤", font=FONT_SMALL, text_color=TEXT_SEC).pack(side="left", padx=10)
        self.username_entry = ctk.CTkEntry(
            u_entry_box, placeholder_text="Enter username", font=FONT_BODY,
            fg_color="transparent", border_width=0, text_color=TEXT_PRI
        )
        self.username_entry.pack(side="left", fill="both", expand=True, padx=(0, 8))

        # Password Field
        field_box2 = ctk.CTkFrame(card, fg_color="transparent")
        field_box2.pack(fill="x", padx=40, pady=(0, 8))
        ctk.CTkLabel(field_box2, text="Password", font=FONT_SMALL_BOLD,
                     text_color=TEXT_PRI).pack(anchor="w", pady=(0, 4))

        p_entry_box = ctk.CTkFrame(field_box2, fg_color="#F8FAFC", border_color=BORDER,
                                   border_width=1, corner_radius=8, height=42)
        p_entry_box.pack(fill="x")
        p_entry_box.pack_propagate(False)
        ctk.CTkLabel(p_entry_box, text="🔒", font=FONT_SMALL, text_color=TEXT_SEC).pack(side="left", padx=10)
        self.password_entry = ctk.CTkEntry(
            p_entry_box, placeholder_text="Enter password", font=FONT_BODY,
            fg_color="transparent", border_width=0, show="•", text_color=TEXT_PRI
        )
        self.password_entry.pack(side="left", fill="both", expand=True)

        # Toggle visibility button
        self.eye_btn = ctk.CTkButton(
            p_entry_box, text="👁", width=34, height=34, fg_color="transparent",
            hover_color="#EDF2F0", text_color=TEXT_SEC, font=FONT_SMALL,
            command=self._toggle_password_visibility
        )
        self.eye_btn.pack(side="right", padx=4)

        # Options Row: Remember Me & Forgot Password
        options_row = ctk.CTkFrame(card, fg_color="transparent")
        options_row.pack(fill="x", padx=40, pady=(4, 12))
        self.remember_var = ctk.BooleanVar(value=True)
        ctk.CTkCheckBox(
            options_row, text="Remember me", variable=self.remember_var,
            font=FONT_SMALL, text_color=TEXT_SEC, checkmark_color=PRIMARY,
            fg_color=PRIMARY, hover_color=PRIMARY_HOVER, height=18, width=18
        ).pack(side="left")

        forgot_btn = ctk.CTkButton(
            options_row, text="Forgot password?", font=FONT_SMALL,
            text_color=PRIMARY, fg_color="transparent", hover_color="#F0F7F4",
            width=100, height=20, command=self._forgot_password
        )
        forgot_btn.pack(side="right")

        # Error / Validation Label
        self.error_label = ctk.CTkLabel(
            card, text="", text_color=DANGER, font=FONT_SMALL, wraplength=320
        )
        self.error_label.pack(padx=40, pady=(0, 6))

        # Login Button
        login_btn = ctk.CTkButton(
            card, text="Login →", font=FONT_H3,
            fg_color=PRIMARY, hover_color=PRIMARY_HOVER, text_color="white",
            height=44, corner_radius=10, command=self._login
        )
        login_btn.pack(fill="x", padx=40, pady=(4, 16))

        ctk.CTkLabel(card, text="Use the account credentials assigned to you. Your role determines which portal features are available.",
                     font=FONT_TINY, text_color=TEXT_SEC, wraplength=330, justify="center").pack(padx=40, pady=(0, 14))

        # Card Footer Divider & Tagline
        ctk.CTkFrame(card, height=1, fg_color=BORDER).pack(fill="x", padx=40, pady=(8, 12))
        ctk.CTkLabel(
            card,
            text="🍽  Tasty Food  |  Better Service  |  Happier Customers",
            font=FONT_TINY,
            text_color=TEXT_SEC
        ).pack(pady=(0, 24))

        # Enter key bindings
        self.password_entry.bind("<Return>", lambda _: self._login())
        self.username_entry.bind("<Return>", lambda _: self.password_entry.focus())

    def _toggle_password_visibility(self):
        self._show_password = not self._show_password
        self.password_entry.configure(show="" if self._show_password else "•")
        self.eye_btn.configure(text="🙈" if self._show_password else "👁")

    def _forgot_password(self):
        self.error_label.configure(
            text="Contact your system administrator to reset or provision your account.",
            text_color=INFO
        )

    def _login(self):
        username = self.username_entry.get()
        password = self.password_entry.get()

        # Strict validation
        try:
            creds = validate_login(username, password)
        except ValidationError as ve:
            self.error_label.configure(text=str(ve), text_color=DANGER)
            return

        # Exception handled DB query
        try:
            conn = get_connection()
            user = conn.execute(
                "SELECT * FROM users WHERE username=? AND is_active=1",
                (creds["username"],),
            ).fetchone()
            if user:
                stored = user["password"]
                valid = (
                    check_password_hash(stored, creds["password"])
                    if stored.startswith(("scrypt:", "pbkdf2:"))
                    else hmac.compare_digest(stored, creds["password"])
                )
                if valid and not stored.startswith(("scrypt:", "pbkdf2:")):
                    conn.execute("UPDATE users SET password=? WHERE id=?", (generate_password_hash(creds["password"]), user["id"]))
                    conn.commit()
                if not valid:
                    user = None
            conn.close()
        except Exception as e:
            log_error("Login", "DB error during login", str(e))
            self.error_label.configure(
                text="⚠️ Unable to connect to database. Please try again.",
                text_color=DANGER
            )
            return

        if user:
            log_info("Login", f"User '{username}' logged in successfully.")
            self.on_login_success(dict(user))
        else:
            log_error("Login", f"Failed login attempt for user '{username}'")
            self.error_label.configure(
                text="❌ Invalid username or password. Please try again.",
                text_color=DANGER
            )
