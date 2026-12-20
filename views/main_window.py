"""Main window: a notebook with one tab per entity + a global Undo button."""
import tkinter as tk
from tkinter import ttk

from views.crud_tab import BooksTab, MembersTab
from views.loans_tab import LoansTab
from views.widgets import handle_errors


class MainWindow:
    def __init__(self, root, controller):
        self._root = root
        self._controller = controller
        root.title("Library Management System")
        root.geometry("1000x680")
        root.minsize(900, 600)
        ttk.Style().theme_use("clam")

        self._build_toolbar()
        self._notebook = ttk.Notebook(root)
        self._notebook.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        self._tabs = [BooksTab(self._notebook, controller),
                      MembersTab(self._notebook, controller),
                      LoansTab(self._notebook, controller)]
        for tab, title in zip(self._tabs, ("Books", "Members", "Loans")):
            self._notebook.add(tab, text=title)

        # Observer pattern: whenever data changes, every tab refreshes itself.
        controller.subscribe(self.refresh_all)

    def _build_toolbar(self):
        bar = ttk.Frame(self._root, padding=10)
        bar.pack(fill="x")
        ttk.Label(bar, text="Library Management System",
                  font=("Segoe UI", 16, "bold")).pack(side="left")
        self._status_var = tk.StringVar()
        ttk.Label(bar, textvariable=self._status_var, foreground="#555").pack(side="right", padx=10)
        ttk.Button(bar, text="Undo last change", command=self.on_undo).pack(side="right")

    def refresh_all(self):
        for tab in self._tabs:
            tab.refresh()

    @handle_errors
    def on_undo(self):
        description = self._controller.undo()
        self._status_var.set(f"Undone: {description}" if description else "Nothing to undo")
