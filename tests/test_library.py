"""Automated tests. They use a separate database (library_test) so real data is never touched.

Run from the project root:   python -m unittest discover -s tests -v
"""
import os
import unittest
from datetime import date, timedelta

os.environ["DB_NAME"] = os.getenv("TEST_DB_NAME", "library_test")

from controllers.library_controller import LibraryController  # noqa: E402
from database.connection import DatabaseConnection  # noqa: E402
from database.setup import initialize_database  # noqa: E402
from models.book import Book  # noqa: E402
from models.loan import Loan  # noqa: E402
from models.member import Member  # noqa: E402
from repositories.book_repository import BookRepository  # noqa: E402
from repositories.loan_repository import LoanRepository  # noqa: E402
from repositories.member_repository import MemberRepository  # noqa: E402
from utils.exceptions import DatabaseError, LibraryError  # noqa: E402
from utils.undo_stack import UndoStack  # noqa: E402


def clean_tables():
    connection = DatabaseConnection().get_connection()
    cursor = connection.cursor()
    cursor.execute("SET FOREIGN_KEY_CHECKS = 0")
    for table in ("loans", "books", "members"):
        cursor.execute(f"TRUNCATE TABLE {table}")
    cursor.execute("SET FOREIGN_KEY_CHECKS = 1")
    connection.commit()
    cursor.close()


class ModelTests(unittest.TestCase):
    def test_book_validation(self):
        with self.assertRaises(ValueError):
            Book("", "Author", "1", 2000, 1)
        with self.assertRaises(ValueError):
            Book("Title", "Author", "1", 2000, -1)
        with self.assertRaises(ValueError):
            Book("Title", "Author", "1", "abc", 1)
        self.assertEqual(Book("  Clean Code ", "R. Martin", "", 2008, 2).title, "Clean Code")

    def test_member_validation(self):
        with self.assertRaises(ValueError):
            Member("Ali", "not-an-email", "", "Student")
        with self.assertRaises(ValueError):
            Member("Ali", "", "abc", "Student")
        with self.assertRaises(ValueError):
            Member("Ali", "", "", "Alien")

    def test_loan_fine(self):
        borrowed = date(2026, 1, 1)
        loan = Loan(1, 1, borrowed, borrowed + timedelta(days=14))
        self.assertEqual(loan.calculate_fine(borrowed + timedelta(days=14)), 0)
        self.assertEqual(loan.calculate_fine(borrowed + timedelta(days=17)), 3 * Loan.FINE_PER_DAY)
        self.assertEqual(loan.status(borrowed + timedelta(days=20)), "Overdue")
        with self.assertRaises(ValueError):
            Loan(1, 1, borrowed, borrowed - timedelta(days=1))

    def test_undo_stack_is_lifo(self):
        stack, order = UndoStack(), []
        stack.push("first", lambda: order.append(1))
        stack.push("second", lambda: order.append(2))
        stack.pop()[1]()
        stack.pop()[1]()
        self.assertEqual(order, [2, 1])
        self.assertIsNone(stack.pop())


class DatabaseTestCase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        initialize_database()

    def setUp(self):
        clean_tables()
        self.controller = LibraryController(BookRepository(), MemberRepository(), LoanRepository())


class RepositoryTests(DatabaseTestCase):
    def test_singleton_connection(self):
        self.assertIs(DatabaseConnection(), DatabaseConnection())

    def test_book_crud(self):
        repo = BookRepository()
        book_id = repo.add(Book("Clean Code", "R. Martin", "111", 2008, 3))
        self.assertEqual(repo.get_by_id(book_id).title, "Clean Code")
        book = repo.get_by_id(book_id)
        book.quantity = 7
        repo.update(book)
        self.assertEqual(repo.get_by_id(book_id).quantity, 7)
        repo.delete(book_id)
        self.assertIsNone(repo.get_by_id(book_id))

    def test_update_only_changes_one_row(self):
        repo = BookRepository()
        first = repo.add(Book("A", "x", "1", 2000, 1))
        second = repo.add(Book("B", "y", "2", 2001, 1))
        book = repo.get_by_id(first)
        book.title = "A changed"
        repo.update(book)
        self.assertEqual(repo.get_by_id(second).title, "B")

    def test_duplicate_isbn_rejected(self):
        repo = BookRepository()
        repo.add(Book("A", "x", "111", 2000, 1))
        with self.assertRaises(DatabaseError):
            repo.add(Book("B", "y", "111", 2001, 1))

    def test_member_crud(self):
        repo = MemberRepository()
        member_id = repo.add(Member("Mariam", "m@test.com", "01012345678", "Student"))
        self.assertEqual(repo.get_by_id(member_id).phone, "01012345678")
        self.assertEqual(len(repo.get_all()), 1)


class ControllerTests(DatabaseTestCase):
    def test_add_update_delete_book_and_dictionary_cache(self):
        c = self.controller
        book = c.add_book("Clean Code", "R. Martin", "111", 2008, 2)
        self.assertIn(book.id, c._books)                       # dictionary lookup
        c.update_book(book.id, "Clean Code 2", "R. Martin", "111", 2009, 5)
        self.assertEqual(c.get_book(book.id).quantity, 5)
        c.delete_book(book.id)
        with self.assertRaises(LibraryError):
            c.get_book(book.id)

    def test_invalid_update_does_not_damage_cache(self):
        c = self.controller
        book = c.add_book("A", "x", "1", 2000, 2)
        with self.assertRaises(ValueError):
            c.update_book(book.id, "", "x", "1", 2000, 2)
        self.assertEqual(c.get_book(book.id).title, "A")

    def test_search(self):
        c = self.controller
        c.add_book("Python Basics", "Ahmed", "1", 2020, 1)
        c.add_book("Databases", "Sara", "2", 2019, 1)
        self.assertEqual([b.title for b in c.list_books("python")], ["Python Basics"])
        self.assertEqual(len(c.list_books("")), 2)

    def test_undo_add_update_delete(self):
        c = self.controller
        book = c.add_book("A", "x", "1", 2000, 1)
        c.update_book(book.id, "B", "x", "1", 2000, 1)
        self.assertEqual(c.undo(), "Update book")
        self.assertEqual(c.get_book(book.id).title, "A")
        c.delete_book(book.id)
        self.assertEqual(c.undo(), "Delete book")
        self.assertEqual(len(c.list_books()), 1)
        c.undo()  # undo the add
        self.assertEqual(c.list_books(), [])
        self.assertIsNone(c.undo())

    def test_borrow_and_return_with_fine(self):
        c = self.controller
        book = c.add_book("A", "x", "1", 2000, 1)
        member = c.add_member("Ali", "", "", "Student")
        loan = c.borrow_book(book.id, member.id, 10)
        self.assertEqual(c.get_book(book.id).quantity, 0)
        with self.assertRaises(LibraryError):                      # no copies left
            c.borrow_book(book.id, member.id)
        late_day = loan.date_due + timedelta(days=4)
        self.assertEqual(c.return_book(loan.id, today=late_day), 4 * Loan.FINE_PER_DAY)
        self.assertEqual(c.get_book(book.id).quantity, 1)
        with self.assertRaises(LibraryError):                      # already returned
            c.return_book(loan.id)

    def test_undo_borrow_restores_stock(self):
        c = self.controller
        book = c.add_book("A", "x", "1", 2000, 2)
        member = c.add_member("Ali", "", "", "Student")
        c.borrow_book(book.id, member.id)
        c.undo()
        self.assertEqual(c.get_book(book.id).quantity, 2)
        self.assertEqual(c.list_loans(), [])

    def test_cannot_delete_book_with_loans(self):
        c = self.controller
        book = c.add_book("A", "x", "1", 2000, 1)
        member = c.add_member("Ali", "", "", "Student")
        c.borrow_book(book.id, member.id)
        with self.assertRaises(DatabaseError):
            c.delete_book(book.id)

    def test_update_due_date_and_validation(self):
        c = self.controller
        book = c.add_book("A", "x", "1", 2000, 1)
        member = c.add_member("Ali", "", "", "Student")
        loan = c.borrow_book(book.id, member.id)
        new_due = (loan.date_borrowed + timedelta(days=30)).isoformat()
        c.update_loan_due_date(loan.id, new_due)
        self.assertEqual(c.list_loans()[0].date_due.isoformat(), new_due)
        with self.assertRaises(ValueError):
            c.update_loan_due_date(loan.id, "31/12/2026")

    def test_observers_are_notified(self):
        calls = []
        self.controller.subscribe(lambda: calls.append(1))
        self.controller.add_book("A", "x", "1", 2000, 1)
        self.controller.undo()
        self.assertEqual(len(calls), 2)

    def test_export_csv(self):
        import csv
        import tempfile
        path = os.path.join(tempfile.mkdtemp(), "out.csv")
        self.controller.export_csv(path, ["ID", "Title"], [(1, "كتاب"), (2, "Book")])
        with open(path, encoding="utf-8-sig") as file:
            self.assertEqual(list(csv.reader(file))[1], ["1", "كتاب"])


if __name__ == "__main__":
    unittest.main()
