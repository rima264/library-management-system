"""Generic CRUD tab (abstract) + the Books and Members tabs that inherit from it.

The View contains NO SQL and NO business rules: every button just calls a
controller method. The abstract hooks (fetch_rows, create, modify, remove...)
are what each concrete tab implements (Inheritance + Abstraction).
"""
import tkinter as tk
from abc import ABC, abstractmethod
from tkinter import filedialog, messagebox, ttk

from models.member import MEMBER_TYPES
from views.widgets import fill_table, handle_errors, make_table


class CrudTab(ttk.Frame, ABC):
    FIELDS = ()    # (key, label, choices or None)
    COLUMNS = ()   # table headings, first one is the id
    WIDTHS = None  # optional column widths

    def __init__(self, parent, controller):
        super().__init__(parent, padding=10)
        self._controller = controller
        self._selected_id = None
        self._vars = {key: tk.StringVar() for key, _, _ in self.FIELDS}
        self._search_var = tk.StringVar()
        self._build_search()
        self._build_form()
        self._build_buttons()
        self._build_table()
        self._search_var.trace_add("write", lambda *_: self.refresh())
        self.clear_form()
        self.refresh()

    # ---- hooks each concrete tab implements ---------------------------------
    @abstractmethod
    def fetch_rows(self, query):
        """Return a list of tuples (id, ...) for the table."""

    @abstractmethod
    def fetch_values(self, entity_id):
        """Return {field key: value} for the form."""

    @abstractmethod
    def create(self, values):
        ...

    @abstractmethod
    def modify(self, entity_id, values):
        ...

    @abstractmethod
    def remove(self, entity_id):
        ...

    def default_values(self):
        return {}

    # ---- building the screen -------------------------------------------------
    def _build_search(self):
        bar = ttk.Frame(self)
        bar.pack(fill="x", pady=(0, 8))
        ttk.Label(bar, text="Search:").pack(side="left")
        ttk.Entry(bar, textvariable=self._search_var, width=40).pack(side="left", padx=6)

    def _build_form(self):
        form = ttk.LabelFrame(self, text="Details", padding=10)
        form.pack(fill="x")
        for row, (key, label, choices) in enumerate(self.FIELDS):
            ttk.Label(form, text=label).grid(row=row, column=0, sticky="w", padx=4, pady=3)
            if choices:
                widget = ttk.Combobox(form, textvariable=self._vars[key], values=choices,
                                      state="readonly", width=37)
            else:
                widget = ttk.Entry(form, textvariable=self._vars[key], width=40)
            widget.grid(row=row, column=1, sticky="w", padx=4)

    def _build_buttons(self):
        bar = ttk.Frame(self)
        bar.pack(fill="x", pady=8)
        for text, command in (("Add", self.on_add), ("Update", self.on_update),
                              ("Delete", self.on_delete), ("Clear", self.clear_form),
                              ("Export CSV", self.on_export)):
            ttk.Button(bar, text=text, command=command).pack(side="left", padx=4)

    def _build_table(self):
        frame, self._table = make_table(self, self.COLUMNS, self.WIDTHS)
        frame.pack(fill="both", expand=True)
        self._table.bind("<<TreeviewSelect>>", self.on_select)

    # ---- screen behaviour ------------------------------------------------------
    def refresh(self):
        fill_table(self._table, self.fetch_rows(self._search_var.get()))

    def clear_form(self):
        self._selected_id = None
        defaults = self.default_values()
        for key, var in self._vars.items():
            var.set(defaults.get(key, ""))
        self._table.selection_remove(self._table.selection())

    def _form_values(self):
        return {key: var.get() for key, var in self._vars.items()}

    def _require_selection(self):
        if self._selected_id is None:
            raise ValueError("Please select a row from the table first")
        return self._selected_id

    def on_select(self, _event=None):
        selection = self._table.selection()
        if not selection:
            return
        self._selected_id = int(selection[0])
        for key, value in self.fetch_values(self._selected_id).items():
            self._vars[key].set("" if value is None else value)

    @handle_errors
    def on_add(self):
        self.create(self._form_values())
        self.clear_form()

    @handle_errors
    def on_update(self):
        self.modify(self._require_selection(), self._form_values())

    @handle_errors
    def on_delete(self):
        entity_id = self._require_selection()
        if messagebox.askyesno("Confirm delete", "Delete the selected record?"):
            self.remove(entity_id)
            self.clear_form()

    @handle_errors
    def on_export(self):
        path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV files", "*.csv")])
        if path:
            rows = [self._table.item(item)["values"] for item in self._table.get_children()]
            self._controller.export_csv(path, self.COLUMNS, rows)
            messagebox.showinfo("Export", f"Saved {len(rows)} rows to:\n{path}")


class BooksTab(CrudTab):
    FIELDS = (("title", "Title", None), ("author", "Author", None), ("isbn", "ISBN", None),
              ("year", "Year", None), ("quantity", "Quantity", None))
    COLUMNS = ("ID", "Title", "Author", "ISBN", "Year", "Quantity")
    WIDTHS = (50, 290, 200, 140, 70, 80)

    def fetch_rows(self, query):
        return [(b.id, b.title, b.author, b.isbn or "", b.year, b.quantity)
                for b in self._controller.list_books(query)]

    def fetch_values(self, book_id):
        book = self._controller.get_book(book_id)
        return {"title": book.title, "author": book.author, "isbn": book.isbn,
                "year": book.year, "quantity": book.quantity}

    def default_values(self):
        return {"quantity": "1"}

    def create(self, values):
        self._controller.add_book(**values)

    def modify(self, book_id, values):
        self._controller.update_book(book_id, **values)

    def remove(self, book_id):
        self._controller.delete_book(book_id)


class MembersTab(CrudTab):
    FIELDS = (("name", "Name", None), ("email", "Email", None), ("phone", "Phone", None),
              ("member_type", "Member type", MEMBER_TYPES))
    COLUMNS = ("ID", "Name", "Email", "Phone", "Type")
    WIDTHS = (50, 220, 260, 150, 100)

    def fetch_rows(self, query):
        return [(m.id, m.name, m.email or "", m.phone or "", m.member_type)
                for m in self._controller.list_members(query)]

    def fetch_values(self, member_id):
        member = self._controller.get_member(member_id)
        return {"name": member.name, "email": member.email, "phone": member.phone,
                "member_type": member.member_type}

    def default_values(self):
        return {"member_type": MEMBER_TYPES[0]}

    def create(self, values):
        self._controller.add_member(**values)

    def modify(self, member_id, values):
        self._controller.update_member(member_id, **values)

    def remove(self, member_id):
        self._controller.delete_member(member_id)
