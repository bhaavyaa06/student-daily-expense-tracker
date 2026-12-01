"""
Student Daily Expense Tracker - Tkinter UI
Run:  python expense_tracker_ui.py
Needs only Python 3.8+ (tkinter comes with Python).
Data is saved automatically in expenses.json next to this file.
"""

import csv
import json
import os
import tkinter as tk
from datetime import date, datetime
from tkinter import filedialog, messagebox, ttk

DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "expenses.json")
CATEGORIES = ["Food", "Travel", "Books", "Stationery", "Rent", "Entertainment", "Other"]
CURRENCY = "₹"

PRIMARY = "#2563eb"
BG = "#f3f4f6"
CARD = "#ffffff"
LEVEL_COLORS = {"Low": "#dcfce7", "Medium": "#fef9c3", "High": "#fee2e2"}


def classify(amount):
    """Low (< 500), Medium (< 1000), High (>= 1000)."""
    if amount < 500:
        return "Low"
    if amount < 1000:
        return "Medium"
    return "High"


class ExpenseApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Student Daily Expense Tracker")
        self.geometry("980x640")
        self.minsize(900, 600)
        self.configure(bg=BG)

        self.records = []          # list of dicts: category, amount, date
        self.load_data()

        self._setup_style()
        self._build_header()
        self._build_body()
        self.refresh()
        self.protocol("WM_DELETE_WINDOW", self.on_close)

    # ------------------------------------------------------------ styling
    def _setup_style(self):
        s = ttk.Style(self)
        s.theme_use("clam")
        s.configure("TFrame", background=BG)
        s.configure("Card.TFrame", background=CARD)
        s.configure("TLabel", background=BG, font=("Segoe UI", 10))
        s.configure("Card.TLabel", background=CARD, font=("Segoe UI", 10))
        s.configure("Primary.TButton", background=PRIMARY, foreground="white",
                    font=("Segoe UI", 10, "bold"), padding=8)
        s.map("Primary.TButton", background=[("active", "#1d4ed8")])
        s.configure("Danger.TButton", background="#dc2626", foreground="white",
                    font=("Segoe UI", 10), padding=6)
        s.map("Danger.TButton", background=[("active", "#b91c1c")])
        s.configure("TButton", font=("Segoe UI", 10), padding=6)
        s.configure("Treeview", rowheight=28, font=("Segoe UI", 10))
        s.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"))

    # ------------------------------------------------------------- layout
    def _build_header(self):
        bar = tk.Frame(self, bg=PRIMARY, height=60)
        bar.pack(fill="x")
        tk.Label(bar, text="💰  Student Daily Expense Tracker", bg=PRIMARY, fg="white",
                 font=("Segoe UI", 18, "bold")).pack(side="left", padx=20, pady=12)

    def _build_body(self):
        body = ttk.Frame(self)
        body.pack(fill="both", expand=True, padx=15, pady=12)
        body.columnconfigure(1, weight=1)
        body.rowconfigure(0, weight=1)

        left = ttk.Frame(body)
        left.grid(row=0, column=0, sticky="ns", padx=(0, 12))
        right = ttk.Frame(body)
        right.grid(row=0, column=1, sticky="nsew")

        self._build_form(left)
        self._build_stats(left)
        self._build_table(right)
        self._build_chart(right)

    def _build_form(self, parent):
        card = ttk.Frame(parent, style="Card.TFrame", padding=15)
        card.pack(fill="x")
        ttk.Label(card, text="Add Expense", style="Card.TLabel",
                  font=("Segoe UI", 12, "bold")).grid(row=0, column=0, columnspan=2,
                                                      sticky="w", pady=(0, 10))

        self.category_var = tk.StringVar(value=CATEGORIES[0])
        self.amount_var = tk.StringVar()
        self.date_var = tk.StringVar(value=date.today().isoformat())

        ttk.Label(card, text="Category", style="Card.TLabel").grid(row=1, column=0, sticky="w")
        ttk.Combobox(card, textvariable=self.category_var, values=CATEGORIES,
                     width=22).grid(row=2, column=0, pady=(2, 8))

        ttk.Label(card, text=f"Amount ({CURRENCY})", style="Card.TLabel").grid(row=3, column=0, sticky="w")
        amount_entry = ttk.Entry(card, textvariable=self.amount_var, width=25)
        amount_entry.grid(row=4, column=0, pady=(2, 8))

        ttk.Label(card, text="Date (YYYY-MM-DD)", style="Card.TLabel").grid(row=5, column=0, sticky="w")
        ttk.Entry(card, textvariable=self.date_var, width=25).grid(row=6, column=0, pady=(2, 12))

        ttk.Button(card, text="➕  Add Expense", style="Primary.TButton",
                   command=self.add_expense).grid(row=7, column=0, sticky="ew")
        amount_entry.bind("<Return>", lambda e: self.add_expense())

    def _build_stats(self, parent):
        self.total_lbl = self._stat_card(parent, "Total Spent")
        self.avg_lbl = self._stat_card(parent, "Average / Expense")
        self.top_lbl = self._stat_card(parent, "Top Category")

    def _stat_card(self, parent, title):
        card = ttk.Frame(parent, style="Card.TFrame", padding=12)
        card.pack(fill="x", pady=(10, 0))
        ttk.Label(card, text=title, style="Card.TLabel", foreground="#6b7280").pack(anchor="w")
        value = ttk.Label(card, text="-", style="Card.TLabel", font=("Segoe UI", 16, "bold"))
        value.pack(anchor="w")
        return value

    def _build_table(self, parent):
        bar = ttk.Frame(parent)
        bar.pack(fill="x", pady=(0, 6))
        ttk.Label(bar, text="Filter:").pack(side="left")
        self.filter_var = tk.StringVar(value="All")
        self.filter_box = ttk.Combobox(bar, textvariable=self.filter_var, width=16, state="readonly")
        self.filter_box.pack(side="left", padx=6)
        self.filter_box.bind("<<ComboboxSelected>>", lambda e: self.refresh())

        ttk.Button(bar, text="Export CSV", command=self.export_csv).pack(side="right")
        ttk.Button(bar, text="🗑 Delete Selected", style="Danger.TButton",
                   command=self.delete_selected).pack(side="right", padx=6)

        frame = ttk.Frame(parent)
        frame.pack(fill="both", expand=True)
        cols = ("no", "category", "amount", "date", "level")
        self.tree = ttk.Treeview(frame, columns=cols, show="headings", selectmode="extended")
        for col, text, w, anchor in [("no", "No", 50, "center"), ("category", "Category", 160, "w"),
                                     ("amount", f"Amount ({CURRENCY})", 120, "e"),
                                     ("date", "Date", 120, "center"), ("level", "Level", 90, "center")]:
            self.tree.heading(col, text=text)
            self.tree.column(col, width=w, anchor=anchor)
        for level, color in LEVEL_COLORS.items():
            self.tree.tag_configure(level, background=color)
        sb = ttk.Scrollbar(frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=sb.set)
        self.tree.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")

    def _build_chart(self, parent):
        ttk.Label(parent, text="Spending by Category",
                  font=("Segoe UI", 11, "bold")).pack(anchor="w", pady=(10, 2))
        self.canvas = tk.Canvas(parent, height=170, bg=CARD, highlightthickness=0)
        self.canvas.pack(fill="x")
        self.canvas.bind("<Configure>", lambda e: self.draw_chart())

    # ------------------------------------------------------------ actions
    def add_expense(self):
        category = self.category_var.get().strip()
        if not category:
            return messagebox.showwarning("Missing category", "Please enter a category.")
        try:
            amount = float(self.amount_var.get())
            if amount <= 0:
                raise ValueError
        except ValueError:
            return messagebox.showerror("Invalid amount", "Enter a positive number, e.g. 250")
        try:
            day = datetime.strptime(self.date_var.get().strip(), "%Y-%m-%d").date()
        except ValueError:
            return messagebox.showerror("Invalid date", "Use format YYYY-MM-DD, e.g. 2026-01-05")

        self.records.append({"category": category, "amount": amount, "date": day.isoformat()})
        self.amount_var.set("")
        self.save_data()
        self.refresh()

    def delete_selected(self):
        selected = self.tree.selection()
        if not selected:
            return messagebox.showinfo("Nothing selected", "Select one or more rows first.")
        if not messagebox.askyesno("Confirm", f"Delete {len(selected)} record(s)?"):
            return
        for idx in sorted((int(i) for i in selected), reverse=True):
            del self.records[idx]
        self.save_data()
        self.refresh()

    def export_csv(self):
        if not self.records:
            return messagebox.showinfo("No data", "Nothing to export yet.")
        path = filedialog.asksaveasfilename(defaultextension=".csv",
                                            filetypes=[("CSV file", "*.csv")],
                                            initialfile="expenses.csv")
        if not path:
            return
        with open(path, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["Category", "Amount", "Date", "Level"])
            for r in self.records:
                writer.writerow([r["category"], f"{r['amount']:.2f}", r["date"], classify(r["amount"])])
        messagebox.showinfo("Exported", f"Saved to {path}")

    # ------------------------------------------------------------ display
    def category_totals(self):
        totals = {}
        for r in self.records:
            totals[r["category"]] = totals.get(r["category"], 0) + r["amount"]
        return totals

    def refresh(self):
        totals = self.category_totals()
        choices = ["All"] + sorted(totals)
        self.filter_box["values"] = choices
        if self.filter_var.get() not in choices:
            self.filter_var.set("All")

        self.tree.delete(*self.tree.get_children())
        shown = 0
        for idx, r in enumerate(self.records):
            if self.filter_var.get() not in ("All", r["category"]):
                continue
            shown += 1
            level = classify(r["amount"])
            self.tree.insert("", "end", iid=str(idx), tags=(level,),
                             values=(shown, r["category"], f"{r['amount']:.2f}", r["date"], level))

        total = sum(r["amount"] for r in self.records)
        avg = total / len(self.records) if self.records else 0
        top = max(totals, key=totals.get) if totals else "-"
        self.total_lbl.config(text=f"{CURRENCY}{total:,.2f}")
        self.avg_lbl.config(text=f"{CURRENCY}{avg:,.2f}")
        self.top_lbl.config(text=top)
        self.draw_chart()

    def draw_chart(self):
        c = self.canvas
        c.delete("all")
        totals = sorted(self.category_totals().items(), key=lambda x: x[1], reverse=True)[:5]
        if not totals:
            c.create_text(c.winfo_width() / 2, 80, text="No expenses yet - add one!", fill="#9ca3af",
                          font=("Segoe UI", 11))
            return
        width = max(c.winfo_width(), 300)
        biggest = totals[0][1]
        bar_max = width - 270
        for i, (cat, amt) in enumerate(totals):
            y = 12 + i * 31
            length = max(4, bar_max * amt / biggest)
            c.create_text(10, y + 10, text=cat, anchor="w", font=("Segoe UI", 10))
            c.create_rectangle(120, y, 120 + length, y + 20, fill=PRIMARY, outline="")
            c.create_text(128 + length, y + 10, text=f"{CURRENCY}{amt:,.0f}", anchor="w",
                          font=("Segoe UI", 9), fill="#374151")

    # -------------------------------------------------------------- data
    def load_data(self):
        try:
            with open(DATA_FILE, encoding="utf-8") as f:
                self.records = json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            self.records = []

    def save_data(self):
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(self.records, f, indent=2)

    def on_close(self):
        self.save_data()
        self.destroy()


if __name__ == "__main__":
    ExpenseApp().mainloop()
