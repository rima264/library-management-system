"""Generates the Use Case and Sequence diagrams as PNG images (matplotlib).

Run from this folder:  python draw_diagrams.py
(The class diagram is rendered from class_diagram.dot with Graphviz.)
"""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Ellipse, FancyBboxPatch, Rectangle  # noqa: E402


# ----------------------------------------------------------------- use case
def draw_use_case(path="use_case_diagram.png"):
    fig, ax = plt.subplots(figsize=(11, 9))
    ax.set_xlim(0, 11)
    ax.set_ylim(0, 9)
    ax.axis("off")

    ax.add_patch(Rectangle((3, 0.4), 7.6, 8.2, fill=False, lw=1.6, ec="#444"))
    ax.text(6.8, 8.2, "Library Management System", ha="center", fontsize=13, weight="bold")

    column_x = 5.6
    labels = ["Manage Books\n(add / view / update / delete)", "Manage Members\n(add / view / update / delete)",
              "Borrow Book", "Return Book", "Change Due Date", "Search / Sort Records",
              "Export CSV", "Undo Last Change"]
    cases = {label: (column_x, 7.2 - index * 0.88) for index, label in enumerate(labels)}
    width = 3.6
    for label, (x, y) in cases.items():
        ax.add_patch(Ellipse((x, y), width, 0.75, fc="#DAE8FC", ec="#336", lw=1.2))
        ax.text(x, y, label, ha="center", va="center", fontsize=9)

    fine_x, fine_y = 9.2, cases["Return Book"][1]
    ax.add_patch(Ellipse((fine_x, fine_y), 2.2, 0.75, fc="#DAE8FC", ec="#336", lw=1.2))
    ax.text(fine_x, fine_y, "Calculate Fine", ha="center", va="center", fontsize=9)

    # actor: stick figure
    ax.add_patch(plt.Circle((1.2, 4.9), 0.22, fc="white", ec="#222", lw=1.5))
    ax.plot([1.2, 1.2], [4.68, 3.9], color="#222", lw=1.5)
    ax.plot([0.8, 1.6], [4.4, 4.4], color="#222", lw=1.5)
    ax.plot([1.2, 0.85], [3.9, 3.3], color="#222", lw=1.5)
    ax.plot([1.2, 1.55], [3.9, 3.3], color="#222", lw=1.5)
    ax.text(1.2, 2.85, "Librarian", ha="center", fontsize=11, weight="bold")

    for label, (x, y) in cases.items():
        ax.plot([1.6, x - width / 2 + 0.25], [4.4, y], color="#555", lw=0.9)

    # <<include>> Return Book -> Calculate Fine
    ax.annotate("", xy=(fine_x - 1.1, fine_y), xytext=(column_x + width / 2, fine_y),
                arrowprops=dict(arrowstyle="->", linestyle="dashed", color="#333"))
    ax.text((column_x + width / 2 + fine_x - 1.1) / 2, fine_y + 0.15, "<<include>>", ha="center",
            fontsize=8, style="italic")

    ax.text(6.8, 0.12, "Actor: Librarian (the person who operates the application)", ha="center",
            fontsize=8, color="#555")
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)


# ----------------------------------------------------------------- sequence
def draw_sequence(path="sequence_add_book.png"):
    participants = ["Librarian", "BooksTab\n(View)", "LibraryController\n(Controller)", "Book\n(Model)",
                    "BookRepository", "DatabaseConnection\n(Singleton)", "MySQL"]
    xs = [1.0, 3.3, 5.7, 8.0, 10.2, 12.6, 14.9]
    top, bottom = 11.2, 0.6

    fig, ax = plt.subplots(figsize=(16, 9))
    ax.set_xlim(0, 16)
    ax.set_ylim(0, 12)
    ax.axis("off")
    ax.text(8, 11.85, "Sequence diagram - Add Book", ha="center", fontsize=14, weight="bold")

    for name, x in zip(participants, xs):
        ax.add_patch(FancyBboxPatch((x - 1.0, top), 2.0, 0.55, boxstyle="round,pad=0.02",
                                    fc="#DAE8FC", ec="#336"))
        ax.text(x, top + 0.275, name, ha="center", va="center", fontsize=8.5, weight="bold")
        ax.plot([x, x], [top, bottom], color="#888", lw=1, ls=(0, (5, 4)))

    def message(i_from, i_to, y, text, dashed=False):
        x1, x2 = xs[i_from], xs[i_to]
        if i_from == i_to:  # self call
            ax.plot([x1, x1 + 0.7, x1 + 0.7], [y, y, y - 0.25], color="#222", lw=1.1)
            ax.annotate("", xy=(x1, y - 0.25), xytext=(x1 + 0.7, y - 0.25),
                        arrowprops=dict(arrowstyle="->", color="#222", lw=1.1))
            ax.text(x1 + 0.8, y - 0.1, text, fontsize=8, va="center")
            return
        ax.annotate("", xy=(x2, y), xytext=(x1, y),
                    arrowprops=dict(arrowstyle="->", color="#222", lw=1.1,
                                    linestyle="dashed" if dashed else "solid"))
        ax.text((x1 + x2) / 2, y + 0.12, text, ha="center", fontsize=8)

    steps = [
        (0, 1, "1. fill form, click [Add]", False),
        (1, 1, "2. on_add() reads the form", False),
        (1, 2, "3. add_book(title, author, isbn, year, quantity)", False),
        (2, 3, "4. Book(...)  - setters validate the data", False),
        (3, 2, "5. book (or ValueError)", True),
        (2, 4, "6. add(book)", False),
        (4, 5, "7. get_connection()", False),
        (4, 6, "8. INSERT INTO books (...) VALUES (...)", False),
        (6, 4, "9. new book_id", True),
        (4, 2, "10. book_id", True),
        (2, 2, "11. store in dict, push undo action", False),
        (2, 1, "12. notify observers -> refresh()", False),
        (1, 0, "13. table shows the new book", True),
    ]
    y = 10.4
    for i_from, i_to, text, dashed in steps:
        message(i_from, i_to, y, text, dashed)
        y -= 0.72 if i_from != i_to else 0.85

    ax.text(8, 0.2, "If validation or the database fails, an error is raised and the View shows a message box "
            "(handle_errors decorator).", ha="center", fontsize=8, color="#555", style="italic")
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    draw_use_case()
    draw_sequence()
    print("Diagrams created.")
