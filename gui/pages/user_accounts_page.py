import customtkinter as ctk

from gui.components import Card, PageHeader
from gui.theme import *
from modules.user_accounts import (
    USER_ROLES, create_user_account, get_account_link_options,
    list_user_accounts, reset_user_password, update_user_account,
)


class UserAccountsPage(ctk.CTkFrame):
    """System-admin-only account lifecycle view for the desktop client."""
    def __init__(self, master, user):
        super().__init__(master, fg_color=BG_PAGE)
        self.user = user
        self._build()
        self._load()

    def _build(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)
        PageHeader(
            self, title="🔐 Login & Account Management",
            subtitle="Create individual logins, assign roles, reset passwords, and disable access.",
            breadcrumbs=["Administrator", "Login Accounts"],
        ).grid(row=0, column=0, sticky="ew", padx=24, pady=(20, 10))

        create = Card(self)
        create.grid(row=1, column=0, sticky="ew", padx=24, pady=(0, 12))
        ctk.CTkLabel(create, text="Create account", font=FONT_H2, text_color=TEXT_PRI).pack(anchor="w", padx=16, pady=(14, 8))
        fields = ctk.CTkFrame(create, fg_color="transparent")
        fields.pack(fill="x", padx=12, pady=(0, 10))
        self.name_entry = ctk.CTkEntry(fields, placeholder_text="Full name", width=180)
        self.name_entry.pack(side="left", padx=4, pady=4)
        self.username_entry = ctk.CTkEntry(fields, placeholder_text="Username", width=150)
        self.username_entry.pack(side="left", padx=4, pady=4)
        self.password_entry = ctk.CTkEntry(fields, placeholder_text="Temporary password (12+)", show="•", width=210)
        self.password_entry.pack(side="left", padx=4, pady=4)
        self.role_menu = ctk.CTkOptionMenu(fields, values=list(USER_ROLES), width=145)
        self.role_menu.pack(side="left", padx=4, pady=4)
        options = get_account_link_options()
        self._create_customer_ids = {f"{x['id']} — {x['name']}": x["id"] for x in options["customers"]}
        self._create_supplier_ids = {f"{x['id']} — {x['supplier_name']}": x["id"] for x in options["suppliers"]}
        self.create_customer = ctk.CTkOptionMenu(fields, values=["No customer link"] + list(self._create_customer_ids), width=180)
        self.create_customer.pack(side="left", padx=4, pady=4)
        self.create_supplier = ctk.CTkOptionMenu(fields, values=["No supplier link"] + list(self._create_supplier_ids), width=180)
        self.create_supplier.pack(side="left", padx=4, pady=4)
        ctk.CTkButton(fields, text="Create login", command=self._create).pack(side="left", padx=4, pady=4)
        ctk.CTkLabel(create, text="Customer and supplier accounts created on the web can be linked to their existing records. Temporary passwords are never displayed again after submission.", font=FONT_TINY, text_color=TEXT_SEC, wraplength=980, justify="left").pack(anchor="w", padx=16, pady=(0, 12))

        self.list_frame = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.list_frame.grid(row=2, column=0, sticky="nsew", padx=24, pady=(0, 20))

    def _create(self):
        ok, message, _ = create_user_account(
            self.username_entry.get(), self.name_entry.get(), self.password_entry.get(), self.role_menu.get(),
            self._create_customer_ids.get(self.create_customer.get()),
            self._create_supplier_ids.get(self.create_supplier.get()),
        )
        self._notice(message, ok)
        if ok:
            self.name_entry.delete(0, "end")
            self.username_entry.delete(0, "end")
            self.password_entry.delete(0, "end")
            self._load()

    def _load(self):
        for child in self.list_frame.winfo_children():
            child.destroy()
        options = get_account_link_options()
        customer_values = [f"{x['id']} — {x['name']}" for x in options["customers"]]
        supplier_values = [f"{x['id']} — {x['supplier_name']}" for x in options["suppliers"]]
        self._customer_ids = {label: int(label.split(" — ", 1)[0]) for label in customer_values}
        self._supplier_ids = {label: int(label.split(" — ", 1)[0]) for label in supplier_values}

        for account in list_user_accounts():
            card = Card(self.list_frame)
            card.pack(fill="x", pady=5)
            top = ctk.CTkFrame(card, fg_color="transparent")
            top.pack(fill="x", padx=12, pady=(10, 4))
            status = "Active" if account["is_active"] else "Disabled"
            ctk.CTkLabel(top, text=f"{account['full_name']}  ·  @{account['username']}", font=FONT_BODY_BOLD, text_color=TEXT_PRI).pack(side="left")
            ctk.CTkLabel(top, text=status, font=FONT_SMALL, text_color=SUCCESS if account["is_active"] else DANGER).pack(side="right")

            controls = ctk.CTkFrame(card, fg_color="transparent")
            controls.pack(fill="x", padx=8, pady=(2, 8))
            name = ctk.CTkEntry(controls, width=170)
            name.insert(0, account["full_name"] or "")
            name.pack(side="left", padx=4, pady=4)
            role = ctk.CTkOptionMenu(controls, values=list(USER_ROLES), width=135)
            role.set(account["role"])
            role.pack(side="left", padx=4, pady=4)
            active = ctk.CTkOptionMenu(controls, values=["Active", "Disabled"], width=105)
            active.set("Active" if account["is_active"] else "Disabled")
            active.pack(side="left", padx=4, pady=4)
            customer = ctk.CTkOptionMenu(controls, values=["No customer link"] + customer_values, width=190)
            customer.set(next((x for x, ident in self._customer_ids.items() if ident == account["customer_id"]), "No customer link"))
            customer.pack(side="left", padx=4, pady=4)
            supplier = ctk.CTkOptionMenu(controls, values=["No supplier link"] + supplier_values, width=190)
            supplier.set(next((x for x, ident in self._supplier_ids.items() if ident == account["supplier_id"]), "No supplier link"))
            supplier.pack(side="left", padx=4, pady=4)
            ctk.CTkButton(controls, text="Save role / access", width=132,
                          command=lambda a=account, n=name, r=role, st=active, c=customer, sp=supplier:
                          self._update(a, n, r, st, c, sp)).pack(side="left", padx=4, pady=4)
            temp = ctk.CTkEntry(controls, placeholder_text="New temp password (12+)", show="•", width=205)
            temp.pack(side="left", padx=4, pady=4)
            ctk.CTkButton(controls, text="Reset password", width=120,
                          command=lambda a=account, p=temp: self._reset(a, p)).pack(side="left", padx=4, pady=4)

    def _update(self, account, name, role, active, customer, supplier):
        customer_id = self._customer_ids.get(customer.get())
        supplier_id = self._supplier_ids.get(supplier.get())
        ok, message = update_user_account(
            self.user["id"], account["id"], name.get(), role.get(), active.get() == "Active",
            customer_id, supplier_id,
        )
        self._notice(message, ok)
        if ok:
            self._load()

    def _reset(self, account, password_entry):
        ok, message = reset_user_password(account["id"], password_entry.get())
        self._notice(message, ok)
        if ok:
            password_entry.delete(0, "end")

    @staticmethod
    def _notice(message, ok):
        from tkinter import messagebox
        (messagebox.showinfo if ok else messagebox.showerror)("Account management", message)
