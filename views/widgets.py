"""Small reusable UI helpers shared by every tab (avoids duplicated code)."""
import functools
from tkinter import messagebox, ttk

from utils.exceptions import LibraryError


def handle_errors(method):
    """Decorator: turns exceptions into friendly message boxes instead of crashes."""
    @functools.wraps(method)
    def wrapper(self, *args, **kwargs):
        try:
            return method(self, *args, **kwargs)
        except (ValueError, LibraryError) as error:
            messagebox.showwarning("Cannot complete the action", str(error))
        except Exception as error:  # last safety net
            messagebox.showerror("Unexpected error", str(error))
    return wrapper


def make_table(parent, columns, widths=None):
    """Create a scrollable Treeview whose headings sort the rows when clicked."""
    frame = ttk.Frame(parent)
    tree = ttk.Treeview(frame, columns=columns, show="headings", selectmode="browse")
    scrollbar = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
    tree.configure(yscrollcommand=scrollbar.set)
    for index, column in enumerate(columns):
        tree.heading(column, text=column, command=lambda c=column: sort_by_column(tree, c))
        width = widths[index] if widths else 110
        tree.column(column, width=width, anchor="w")
    tree.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")
    return frame, tree


def sort_by_column(tree, column, descending=False):
    rows = [(tree.set(item, column), item) for item in tree.get_children("")]
    try:
        rows.sort(key=lambda row: float(row[0]), reverse=descending)
    except ValueError:
        rows.sort(key=lambda row: row[0].lower(), reverse=descending)
    for position, (_, item) in enumerate(rows):
        tree.move(item, "", position)
    tree.heading(column, command=lambda: sort_by_column(tree, column, not descending))


def fill_table(tree, rows):
    """Replace the table content. The first value of each row is the record id."""
    tree.delete(*tree.get_children())
    for row in rows:
        tree.insert("", "end", iid=str(row[0]), values=row)
