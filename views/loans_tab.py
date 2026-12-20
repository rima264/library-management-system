"""Loans tab: borrow a book, return it (with fine), change due date, delete."""
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from views.widgets import fill_table, handle_errors, make_table


class LoansTab(ttk.Frame):
    COLUMNS = ("ID", "Book", "Member", "Borrowed", "Due", "Status", "Fine")

    def __init__(self, parent, controller):
        super().__init__(parent, padding=10)
        self._controller = controller
        self._selected_id = None
        self._book_choices = {}     # dictionary: text shown in the combobox -> book id
        self._member_choices = {}   # dictionary: text shown in the combobox -> member id
        self._book_var = tk.StringVar()
        self._member_var = tk.StringVar()
        self._days_var = tk.StringVar(value=str(controller.DEFAULT_LOAN_DAYS))
        self._due_var = tk.StringVar()
        self._active_only_var = tk.BooleanVar(value=False)
        self._search_var = tk.StringVar()
        self._build_form()
        self._build_buttons()
        self._build_table()
        self._search_var.trace_add("write", lambda *_: self.refresh())
        self.refresh()

    def _build_form(self):
        form = ttk.LabelFrame(self, text="Borrow a book", padding=10)
        form.pack(fill="x")
        ttk.Label(form, text="Book").grid(row=0, column=0, sticky="w", padx=4, pady=3)
        self._book_box = ttk.Combobox(form, textvariable=self._book_var, state="readonly", width=50)
        self._book_box.grid(row=0, column=1, sticky="w", padx=4)
        ttk.Label(form, text="Member").grid(row=1, column=0, sticky="w", padx=4, pady=3)
        self._member_box = ttk.Combobox(form, textvariable=self._member_var, state="readonly", width=50)
        self._member_box.grid(row=1, column=1, sticky="w", padx=4)
        ttk.Label(form, text="Loan days").grid(row=2, column=0, sticky="w", padx=4, pady=3)
        ttk.Entry(form, textvariable=self._days_var, width=8).grid(row=2, column=1, sticky="w", padx=4)

    def _build_buttons(self):
        bar = ttk.Frame(self)
        bar.pack(fill="x", pady=8)
        for text, command in (("Borrow", self.on_borrow), ("Return selected", self.on_return),
                              ("Delete", self.on_delete), ("Export CSV", self.on_export)):
            ttk.Button(bar, text=text, command=command).pack(side="left", padx=4)
        ttk.Label(bar, text="Due (YYYY-MM-DD):").pack(side="left", padx=(12, 4))
        ttk.Entry(bar, textvariable=self._due_var, width=12).pack(side="left")
        ttk.Button(bar, text="Set due date", command=self.on_update_due).pack(side="left", padx=4)

        filters = ttk.Frame(self)
        filters.pack(fill="x")
        ttk.Label(filters, text="Search:").pack(side="left")
        ttk.Entry(filters, textvariable=self._search_var, width=30).pack(side="left", padx=6)
        ttk.Checkbutton(filters, text="Show only active loans", variable=self._active_only_var,
                        command=self.refresh).pack(side="left", padx=10)

    def _build_table(self):
        frame, self._table = make_table(self, self.COLUMNS, (50, 220, 160, 100, 100, 90, 70))
        frame.pack(fill="both", expand=True, pady=(8, 0))
        self._table.bind("<<TreeviewSelect>>", self.on_select)

    def refresh(self):
        self._refresh_choices()
        loans = self._controller.list_loans(self._active_only_var.get(), self._search_var.get())
        fill_table(self._table, [(l.id, l.book_title, l.member_name, l.date_borrowed, l.date_due,
                                  l.status(), l.calculate_fine()) for l in loans])
        self._selected_id = None

    def _refresh_choices(self):
        self._book_choices = {f"{b.id} - {b.title} ({b.quantity} left)": b.id
                              for b in self._controller.list_books() if b.is_available()}
        self._member_choices = {f"{m.id} - {m.name}": m.id for m in self._controller.list_members()}
        self._book_box["values"] = list(self._book_choices)
        self._member_box["values"] = list(self._member_choices)
        for var, choices in ((self._book_var, self._book_choices), (self._member_var, self._member_choices)):
            if var.get() not in choices:
                var.set("")

    def on_select(self, _event=None):
        selection = self._table.selection()
        if selection:
            self._selected_id = int(selection[0])
            self._due_var.set(self._table.set(selection[0], "Due"))

    def _require_selection(self):
        if self._selected_id is None:
            raise ValueError("Please select a loan from the table first")
        return self._selected_id

    @handle_errors
    def on_borrow(self):
        if self._book_var.get() not in self._book_choices:
            raise ValueError("Please choose a book")
        if self._member_var.get() not in self._member_choices:
            raise ValueError("Please choose a member")
        self._controller.borrow_book(self._book_choices[self._book_var.get()],
                                     self._member_choices[self._member_var.get()],
                                     self._days_var.get())

    @handle_errors
    def on_return(self):
        fine = self._controller.return_book(self._require_selection())
        message = "Book returned on time." if fine == 0 else f"Book returned late. Fine: {fine}"
        messagebox.showinfo("Return", message)

    @handle_errors
    def on_update_due(self):
        self._controller.update_loan_due_date(self._require_selection(), self._due_var.get())

    @handle_errors
    def on_delete(self):
        loan_id = self._require_selection()
        if messagebox.askyesno("Confirm delete", "Delete the selected loan record?"):
            self._controller.delete_loan(loan_id)

    @handle_errors
    def on_export(self):
        path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV files", "*.csv")])
        if path:
            rows = [self._table.item(item)["values"] for item in self._table.get_children()]
            self._controller.export_csv(path, self.COLUMNS, rows)
            messagebox.showinfo("Export", f"Saved {len(rows)} rows to:\n{path}")
