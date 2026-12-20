"""Application entry point: wires the layers together and starts the GUI."""
import tkinter as tk
from tkinter import messagebox

from controllers.library_controller import LibraryController
from repositories.book_repository import BookRepository
from repositories.loan_repository import LoanRepository
from repositories.member_repository import MemberRepository
from views.main_window import MainWindow


def main():
    root = tk.Tk()
    try:
        controller = LibraryController(BookRepository(), MemberRepository(), LoanRepository())
    except Exception as error:
        messagebox.showerror(
            "Cannot connect to the database",
            f"{error}\n\nCheck your .env file and run:  python -m database.setup")
        root.destroy()
        return
    MainWindow(root, controller)
    root.mainloop()


if __name__ == "__main__":
    main()
