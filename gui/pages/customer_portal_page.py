"""Customer and supplier voice pages for the desktop application."""
import customtkinter as ctk

from database.db import get_connection
from gui.components import Card, PageHeader
from gui.theme import *
from modules.menu import get_all_menu_items
from modules.orders import add_order_item, create_order, delete_order
from quality.customer_feedback import ISSUE_CATEGORIES, submit_feedback
from quality.validator import ValidationError, require_positive_int


class CustomerPortalPage(ctk.CTkFrame):
    def __init__(self, master, user):
        super().__init__(master, fg_color=BG_PAGE)
        self.user = user
        self.customer_id = user.get("customer_id")
        self._item_by_label = {}
        self._build()
        self._load_orders()

    def _build(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)
        PageHeader(self, title="👤 Customer Voice Portal",
                   subtitle="Place an order, track its progress, and share feedback after billing.",
                   breadcrumbs=["Customer", "Orders & Feedback"]).grid(
                       row=0, column=0, sticky="ew", padx=24, pady=(20, 10))
        card = Card(self)
        card.grid(row=1, column=0, sticky="ew", padx=24, pady=(0, 12))
        ctk.CTkLabel(card, text="Place an order", font=FONT_H2, text_color=TEXT_PRI).pack(anchor="w", padx=18, pady=(16, 8))
        row = ctk.CTkFrame(card, fg_color="transparent")
        row.pack(fill="x", padx=18, pady=(0, 10))
        self.items = get_all_menu_items(available_only=True)
        labels = [f"{item['name']}  ·  ₹{item['price']:.2f}" for item in self.items]
        self._item_by_label = dict(zip(labels, self.items))
        self.item_choice = ctk.StringVar(value=labels[0] if labels else "No items available")
        self.item_menu = ctk.CTkOptionMenu(row, values=labels or ["No items available"], variable=self.item_choice,
                                           width=330, fg_color=BG_CARD_ALT, button_color=PRIMARY,
                                           button_hover_color=PRIMARY_HOVER, text_color=TEXT_PRI)
        self.item_menu.pack(side="left", padx=(0, 10))
        ctk.CTkLabel(row, text="Quantity", font=FONT_SMALL_BOLD, text_color=TEXT_SEC).pack(side="left", padx=(0, 6))
        self.quantity_entry = ctk.CTkEntry(row, width=72, placeholder_text="1")
        self.quantity_entry.insert(0, "1")
        self.quantity_entry.pack(side="left", padx=(0, 12))
        ctk.CTkButton(row, text="Send order", command=self._place_order,
                      fg_color=PRIMARY, hover_color=PRIMARY_HOVER).pack(side="left")
        self.message = ctk.CTkLabel(card, text="Your account only shows orders linked to your customer profile.",
                                    font=FONT_SMALL, text_color=TEXT_SEC, anchor="w")
        self.message.pack(fill="x", padx=18, pady=(0, 14))

        history = Card(self)
        history.grid(row=2, column=0, sticky="nsew", padx=24, pady=(0, 20))
        ctk.CTkLabel(history, text="My orders and feedback", font=FONT_H2, text_color=TEXT_PRI).pack(anchor="w", padx=18, pady=(16, 8))
        self.order_list = ctk.CTkScrollableFrame(history, fg_color="transparent")
        self.order_list.pack(fill="both", expand=True, padx=12, pady=(0, 12))

    def _place_order(self):
        item = self._item_by_label.get(self.item_choice.get())
        if not item or not self.customer_id:
            self.message.configure(text="No available menu item or customer account is linked.", text_color=DANGER)
            return
        try:
            quantity = require_positive_int(self.quantity_entry.get(), "Quantity")
        except ValidationError as exc:
            self.message.configure(text=str(exc), text_color=DANGER)
            return
        ok, result = create_order(self.customer_id)
        if not ok:
            self.message.configure(text=str(result), text_color=DANGER)
            return
        order_id = result
        ok, result = add_order_item(order_id, item["id"], quantity, item["price"])
        if not ok:
            delete_order(order_id)
            self.message.configure(text=str(result), text_color=DANGER)
            return
        self.message.configure(text="Order sent to the restaurant team.", text_color=SUCCESS)
        self._load_orders()

    def _load_orders(self):
        for child in self.order_list.winfo_children():
            child.destroy()
        if not self.customer_id:
            ctk.CTkLabel(self.order_list, text="No customer profile is linked to this login.", text_color=DANGER).pack(pady=20)
            return
        conn = get_connection()
        try:
            orders = conn.execute(
                """SELECT o.id, o.status, o.created_at, b.total, f.id AS feedback_id
                   FROM orders o LEFT JOIN bills b ON b.order_id=o.id
                   LEFT JOIN customer_feedback f ON f.order_id=o.id
                   WHERE o.customer_id=? ORDER BY o.created_at DESC LIMIT 25""", (self.customer_id,)
            ).fetchall()
        finally:
            conn.close()
        if not orders:
            ctk.CTkLabel(self.order_list, text="No orders yet. Choose a menu item above to get started.", text_color=TEXT_SEC).pack(pady=24)
            return
        for order in orders:
            row = Card(self.order_list, fg_color=BG_CARD_ALT)
            row.pack(fill="x", padx=4, pady=5)
            left = ctk.CTkFrame(row, fg_color="transparent")
            left.pack(side="left", fill="x", expand=True, padx=14, pady=10)
            amount = f"₹ {order['total']:,.2f}" if order["total"] is not None else "Bill pending"
            ctk.CTkLabel(left, text=f"Order #{order['id']}  ·  {order['status'].title()}  ·  {amount}",
                         font=FONT_SMALL_BOLD, text_color=TEXT_PRI).pack(anchor="w")
            ctk.CTkLabel(left, text=f"Placed {order['created_at']}", font=FONT_TINY, text_color=TEXT_SEC).pack(anchor="w", pady=(3, 0))
            if order["total"] is not None and not order["feedback_id"]:
                ctk.CTkButton(row, text="Share feedback", width=120,
                              command=lambda oid=order["id"]: self._feedback_dialog(oid)).pack(side="right", padx=12, pady=10)
            elif order["feedback_id"]:
                ctk.CTkLabel(row, text="Feedback sent", text_color=SUCCESS, font=FONT_SMALL_BOLD).pack(side="right", padx=14)

    def _feedback_dialog(self, order_id):
        dialog = ctk.CTkToplevel(self)
        dialog.title(f"Feedback for order #{order_id}")
        dialog.geometry("460x570")
        dialog.transient(self.winfo_toplevel())
        dialog.grab_set()
        ctk.CTkLabel(dialog, text="How was your visit?", font=FONT_TITLE, text_color=TEXT_PRI).pack(anchor="w", padx=24, pady=(22, 12))
        ratings = {}
        for key, label in (("overall", "Overall satisfaction"), ("order", "Order accuracy"), ("billing", "Billing accuracy"), ("speed", "Service speed")):
            ctk.CTkLabel(dialog, text=label, font=FONT_SMALL_BOLD, text_color=TEXT_SEC).pack(anchor="w", padx=24, pady=(8, 3))
            var = ctk.StringVar(value="5")
            ctk.CTkOptionMenu(dialog, values=["1", "2", "3", "4", "5"], variable=var,
                              fg_color=BG_CARD_ALT, button_color=PRIMARY, text_color=TEXT_PRI).pack(fill="x", padx=24)
            ratings[key] = var
        ctk.CTkLabel(dialog, text="Issue area", font=FONT_SMALL_BOLD, text_color=TEXT_SEC).pack(anchor="w", padx=24, pady=(10, 3))
        category = ctk.StringVar(value=ISSUE_CATEGORIES[0])
        ctk.CTkOptionMenu(dialog, values=list(ISSUE_CATEGORIES), variable=category,
                          fg_color=BG_CARD_ALT, button_color=PRIMARY, text_color=TEXT_PRI).pack(fill="x", padx=24)
        comment = ctk.CTkTextbox(dialog, height=72)
        comment.pack(fill="x", padx=24, pady=12)
        status = ctk.CTkLabel(dialog, text="", text_color=DANGER, font=FONT_SMALL)
        status.pack()
        def save():
            ok, message = submit_feedback(order_id, ratings["overall"].get(), ratings["order"].get(),
                                          ratings["billing"].get(), ratings["speed"].get(),
                                          category.get(), comment.get("1.0", "end").strip())
            if ok:
                dialog.destroy()
                self._load_orders()
            else:
                status.configure(text=message)
        ctk.CTkButton(dialog, text="Submit feedback", command=save,
                      fg_color=PRIMARY, hover_color=PRIMARY_HOVER).pack(pady=(4, 18))


class SupplierPortalPage(ctk.CTkFrame):
    TOPICS = ("Order information", "Delivery coordination", "Receiving process", "Payment communication", "Other")

    def __init__(self, master, user):
        super().__init__(master, fg_color=BG_PAGE)
        self.supplier_id = user.get("supplier_id")
        self._build()
        self._load_reports()

    def _build(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)
        PageHeader(self, title="🚚 Supplier Voice Portal",
                   subtitle="Share feedback about the restaurant's ordering and delivery processes.",
                   breadcrumbs=["Supplier", "Partnership Feedback"]).grid(row=0, column=0, sticky="ew", padx=24, pady=(20, 10))
        card = Card(self)
        card.grid(row=1, column=0, sticky="ew", padx=24, pady=(0, 12))
        ctk.CTkLabel(card, text="Send feedback", font=FONT_H2, text_color=TEXT_PRI).pack(anchor="w", padx=18, pady=(16, 8))
        self.topic = ctk.StringVar(value=self.TOPICS[0])
        ctk.CTkOptionMenu(card, values=list(self.TOPICS), variable=self.topic, fg_color=BG_CARD_ALT,
                          button_color=PRIMARY, text_color=TEXT_PRI).pack(anchor="w", padx=18, pady=5)
        self.rating = ctk.StringVar(value="5")
        ctk.CTkOptionMenu(card, values=["1", "2", "3", "4", "5"], variable=self.rating,
                          fg_color=BG_CARD_ALT, button_color=PRIMARY, text_color=TEXT_PRI).pack(anchor="w", padx=18, pady=5)
        self.comment = ctk.CTkTextbox(card, height=90)
        self.comment.pack(fill="x", padx=18, pady=8)
        self.message = ctk.CTkLabel(card, text="This measures supplier-reported process experience, not goods inspection.", text_color=TEXT_SEC, font=FONT_SMALL)
        self.message.pack(anchor="w", padx=18, pady=(0, 8))
        ctk.CTkButton(card, text="Send feedback", command=self._submit, fg_color=PRIMARY,
                      hover_color=PRIMARY_HOVER).pack(anchor="w", padx=18, pady=(0, 16))
        history = Card(self)
        history.grid(row=2, column=0, sticky="nsew", padx=24, pady=(0, 20))
        ctk.CTkLabel(history, text="My feedback and follow-up", font=FONT_H2, text_color=TEXT_PRI).pack(anchor="w", padx=18, pady=(16, 8))
        self.report_list = ctk.CTkScrollableFrame(history, fg_color="transparent")
        self.report_list.pack(fill="both", expand=True, padx=12, pady=(0, 12))

    def _submit(self):
        note = self.comment.get("1.0", "end").strip()
        if not self.supplier_id or not note:
            self.message.configure(text="A supplier account and a short feedback note are required.", text_color=DANGER)
            return
        conn = get_connection()
        try:
            conn.execute("INSERT INTO supplier_feedback (supplier_id, feedback_topic, partnership_rating, comment) VALUES (?, ?, ?, ?)",
                         (self.supplier_id, self.topic.get(), int(self.rating.get()), note[:1000]))
            conn.commit()
        finally:
            conn.close()
        self.comment.delete("1.0", "end")
        self.message.configure(text="Feedback recorded for the manager's improvement review.", text_color=SUCCESS)
        self._load_reports()

    def _load_reports(self):
        for child in self.report_list.winfo_children():
            child.destroy()
        conn = get_connection()
        try:
            rows = conn.execute("SELECT * FROM supplier_feedback WHERE supplier_id=? ORDER BY submitted_at DESC LIMIT 50", (self.supplier_id,)).fetchall()
        finally:
            conn.close()
        if not rows:
            ctk.CTkLabel(self.report_list, text="No feedback submitted yet.", text_color=TEXT_SEC).pack(pady=20)
        for report in rows:
            card = Card(self.report_list, fg_color=BG_CARD_ALT)
            card.pack(fill="x", padx=4, pady=4)
            ctk.CTkLabel(card, text=f"{report['feedback_topic']}  ·  {report['partnership_rating']}/5  ·  {report['status']}",
                         font=FONT_SMALL_BOLD, text_color=TEXT_PRI).pack(anchor="w", padx=14, pady=(10, 3))
            ctk.CTkLabel(card, text=report["comment"], font=FONT_SMALL, text_color=TEXT_SEC, wraplength=900, justify="left").pack(anchor="w", padx=14, pady=(0, 5))
            if report["response_note"]:
                ctk.CTkLabel(card, text=f"Restaurant response: {report['response_note']}", font=FONT_SMALL, text_color=SUCCESS,
                             wraplength=900, justify="left").pack(anchor="w", padx=14, pady=(0, 10))


class SupplierQualityPage(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color=BG_PAGE)
        self._build()
        self._load_reports()

    def _build(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)
        PageHeader(self, title="📦 Supplier Quality Review",
                   subtitle="Review supplier-reported process friction and record follow-up actions.",
                   breadcrumbs=["TQM", "Supplier Quality"]).grid(row=0, column=0, sticky="ew", padx=24, pady=(20, 10))
        self.list = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.list.grid(row=1, column=0, sticky="nsew", padx=24, pady=(0, 20))

    def _load_reports(self):
        for child in self.list.winfo_children():
            child.destroy()
        conn = get_connection()
        try:
            rows = conn.execute("""SELECT f.*, s.supplier_name FROM supplier_feedback f
                                  JOIN suppliers s ON s.id=f.supplier_id ORDER BY f.submitted_at DESC LIMIT 100""").fetchall()
        finally:
            conn.close()
        if not rows:
            ctk.CTkLabel(self.list, text="No supplier feedback has been recorded.", text_color=TEXT_SEC).pack(pady=30)
        for report in rows:
            card = Card(self.list)
            card.pack(fill="x", pady=6)
            ctk.CTkLabel(card, text=f"{report['supplier_name']} · {report['feedback_topic']} · {report['partnership_rating']}/5",
                         font=FONT_SMALL_BOLD, text_color=TEXT_PRI).pack(anchor="w", padx=16, pady=(12, 4))
            ctk.CTkLabel(card, text=report["comment"], font=FONT_SMALL, text_color=TEXT_SEC,
                         wraplength=1000, justify="left").pack(anchor="w", padx=16, pady=(0, 8))
            row = ctk.CTkFrame(card, fg_color="transparent")
            row.pack(fill="x", padx=16, pady=(0, 12))
            status = ctk.StringVar(value=report["status"])
            ctk.CTkOptionMenu(row, values=["New", "Reviewing", "Action agreed", "Closed"], variable=status,
                              width=150, fg_color=BG_CARD_ALT, button_color=PRIMARY, text_color=TEXT_PRI).pack(side="left", padx=(0, 8))
            owner = ctk.CTkEntry(row, width=160, placeholder_text="Action owner")
            owner.insert(0, report["action_owner"] or "")
            owner.pack(side="left", padx=4)
            response = ctk.CTkEntry(row, placeholder_text="Response or next action", width=360)
            response.insert(0, report["response_note"] or "")
            response.pack(side="left", padx=4, fill="x", expand=True)
            ctk.CTkButton(row, text="Save follow-up", width=130,
                          command=lambda fid=report["id"], st=status, ow=owner, rs=response: self._save(fid, st.get(), ow.get(), rs.get())).pack(side="left", padx=(8, 0))

    def _save(self, feedback_id, status, owner, response):
        conn = get_connection()
        try:
            conn.execute("""UPDATE supplier_feedback SET status=?, action_owner=?, response_note=?, reviewed_at=CURRENT_TIMESTAMP WHERE id=?""",
                         (status, owner[:120], response[:2000], feedback_id))
            conn.commit()
        finally:
            conn.close()
        self._load_reports()
