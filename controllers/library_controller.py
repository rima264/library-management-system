"""Controller (the "C" in MVC) - all business logic lives here.

* The View calls these methods and never touches the database.
* The controller talks to the database ONLY through repositories.
* Data structures used:
    - dict  : {id: entity} caches for O(1) lookup (books, members)
    - list  : results returned to the view (rows of a table)
    - stack : UndoStack (LIFO) to undo the last change
* Observer pattern: views subscribe() and are notified after every change.
"""
import copy
import csv
from datetime import date, datetime, timedelta

from models.book import Book
from models.loan import Loan
from models.member import Member
from utils.exceptions import LibraryError
from utils.undo_stack import UndoStack


class LibraryController:
    DEFAULT_LOAN_DAYS = 14

    def __init__(self, book_repository, member_repository, loan_repository):
        self._book_repo = book_repository
        self._member_repo = member_repository
        self._loan_repo = loan_repository
        self._books = {}      # dictionary: book_id   -> Book
        self._members = {}    # dictionary: member_id -> Member
        self._undo = UndoStack()
        self._observers = []
        self.reload()

    # ------------------------------------------------------------------ observer
    def subscribe(self, callback):
        self._observers.append(callback)

    def _notify(self):
        for callback in self._observers:
            callback()

    def reload(self):
        self._books = {book.id: book for book in self._book_repo.get_all()}
        self._members = {member.id: member for member in self._member_repo.get_all()}

    # ------------------------------------------------------------ generic helpers
    @staticmethod
    def _find(cache, entity_id, label):
        entity = cache.get(entity_id)
        if entity is None:
            raise LibraryError(f"{label} #{entity_id} was not found")
        return entity

    def _add_entity(self, repository, cache, entity, label):
        entity.id = repository.add(entity)
        cache[entity.id] = entity

        def undo():
            repository.delete(entity.id)
            cache.pop(entity.id, None)

        self._undo.push(f"Add {label}", undo)
        self._notify()
        return entity

    def _update_entity(self, repository, cache, entity_id, apply_changes, label):
        old = self._find(cache, entity_id, label)
        updated = copy.copy(old)          # change a copy: if validation fails, nothing is damaged
        apply_changes(updated)
        repository.update(updated)
        cache[entity_id] = updated

        def undo():
            repository.update(old)
            cache[entity_id] = old

        self._undo.push(f"Update {label}", undo)
        self._notify()
        return updated

    def _delete_entity(self, repository, cache, entity_id, label):
        entity = self._find(cache, entity_id, label)
        repository.delete(entity_id)
        del cache[entity_id]

        def undo():
            entity.id = repository.add(entity)
            cache[entity.id] = entity

        self._undo.push(f"Delete {label}", undo)
        self._notify()

    @staticmethod
    def _matches(query, *texts):
        query = query.strip().lower()
        return not query or any(query in str(text or "").lower() for text in texts)

    # --------------------------------------------------------------------- books
    def list_books(self, query=""):
        return [b for b in self._books.values() if self._matches(query, b.title, b.author, b.isbn)]

    def get_book(self, book_id):
        return self._find(self._books, book_id, "Book")

    def add_book(self, title, author, isbn, year, quantity):
        book = Book(title, author, isbn, year, quantity)        # validates the input
        return self._add_entity(self._book_repo, self._books, book, f"book '{book.title}'")

    def update_book(self, book_id, title, author, isbn, year, quantity):
        def apply(book):
            book.title, book.author, book.isbn = title, author, isbn
            book.year, book.quantity = year, quantity
        return self._update_entity(self._book_repo, self._books, book_id, apply, "book")

    def delete_book(self, book_id):
        self._delete_entity(self._book_repo, self._books, book_id, "book")

    # ------------------------------------------------------------------- members
    def list_members(self, query=""):
        return [m for m in self._members.values() if self._matches(query, m.name, m.email, m.phone)]

    def get_member(self, member_id):
        return self._find(self._members, member_id, "Member")

    def add_member(self, name, email, phone, member_type):
        member = Member(name, email, phone, member_type)
        return self._add_entity(self._member_repo, self._members, member, f"member '{member.name}'")

    def update_member(self, member_id, name, email, phone, member_type):
        def apply(member):
            member.name, member.email = name, email
            member.phone, member.member_type = phone, member_type
        return self._update_entity(self._member_repo, self._members, member_id, apply, "member")

    def delete_member(self, member_id):
        self._delete_entity(self._member_repo, self._members, member_id, "member")

    # --------------------------------------------------------------------- loans
    def list_loans(self, active_only=False, query=""):
        loans = [l for l in self._loan_repo.get_all()
                 if self._matches(query, l.book_title, l.member_name)]
        return [l for l in loans if not l.returned] if active_only else loans

    @staticmethod
    def _parse_date(text, field_name):
        try:
            return datetime.strptime(str(text).strip(), "%Y-%m-%d").date()
        except ValueError:
            raise ValueError(f"{field_name} must be in the format YYYY-MM-DD") from None

    def _change_stock(self, book_id, delta):
        """Add/remove copies of a book (used by borrow / return)."""
        book = copy.copy(self.get_book(book_id))
        book.quantity = book.quantity + delta
        self._book_repo.update(book)
        self._books[book_id] = book

    def borrow_book(self, book_id, member_id, days=DEFAULT_LOAN_DAYS):
        book = self.get_book(book_id)
        self.get_member(member_id)
        if not book.is_available():
            raise LibraryError(f"No copies of '{book.title}' are available")
        days = int(days)
        if days < 1:
            raise ValueError("Loan period must be at least 1 day")

        today = date.today()
        loan = Loan(book_id, member_id, today, today + timedelta(days=days))
        loan.id = self._loan_repo.add(loan)
        try:
            self._change_stock(book_id, -1)
        except Exception:
            self._loan_repo.delete(loan.id)   # keep data consistent
            raise

        def undo():
            self._loan_repo.delete(loan.id)
            self._change_stock(book_id, +1)

        self._undo.push("Borrow book", undo)
        self._notify()
        return loan

    def return_book(self, loan_id, today=None):
        """Mark a loan as returned and return the fine (0 if on time)."""
        loan = self._loan_repo.get_by_id(loan_id)
        if loan is None:
            raise LibraryError(f"Loan #{loan_id} was not found")
        if loan.returned:
            raise LibraryError("This book was already returned")

        loan.returned = True
        loan.date_returned = today or date.today()
        self._loan_repo.update(loan)
        self._change_stock(loan.book_id, +1)

        def undo():
            loan.returned, loan.date_returned = False, None
            self._loan_repo.update(loan)
            self._change_stock(loan.book_id, -1)

        self._undo.push("Return book", undo)
        self._notify()
        return loan.calculate_fine()

    def update_loan_due_date(self, loan_id, due_text):
        loan = self._loan_repo.get_by_id(loan_id)
        if loan is None:
            raise LibraryError(f"Loan #{loan_id} was not found")
        old_due = loan.date_due
        loan.date_due = self._parse_date(due_text, "Due date")
        self._loan_repo.update(loan)

        def undo():
            loan.date_due = old_due
            self._loan_repo.update(loan)

        self._undo.push("Change due date", undo)
        self._notify()

    def delete_loan(self, loan_id):
        loan = self._loan_repo.get_by_id(loan_id)
        if loan is None:
            raise LibraryError(f"Loan #{loan_id} was not found")
        self._loan_repo.delete(loan_id)
        if not loan.returned:
            self._change_stock(loan.book_id, +1)   # the copy is back on the shelf

        def undo():
            loan.id = self._loan_repo.add(loan)
            if not loan.returned:
                self._change_stock(loan.book_id, -1)

        self._undo.push("Delete loan", undo)
        self._notify()

    # ---------------------------------------------------------------------- undo
    def can_undo(self):
        return not self._undo.is_empty()

    def undo(self):
        """Reverse the most recent change. Returns its description, or None."""
        action = self._undo.pop()
        if action is None:
            return None
        description, undo_function = action
        undo_function()
        self._notify()
        return description

    # -------------------------------------------------------------------- export
    @staticmethod
    def export_csv(path, header, rows):
        with open(path, "w", newline="", encoding="utf-8-sig") as file:
            writer = csv.writer(file)
            writer.writerow(header)
            writer.writerows(rows)
