from models.book import Book
from repositories.base_repository import BaseRepository

_COLUMNS = "book_id, title, author, isbn, year, quantity"


class BookRepository(BaseRepository):
    @staticmethod
    def _to_book(row):
        return Book(row[1], row[2], row[3], row[4], row[5], book_id=row[0])

    def add(self, book):
        query = "INSERT INTO books (title, author, isbn, year, quantity) VALUES (%s, %s, %s, %s, %s)"
        return self._execute(query, (book.title, book.author, book.isbn, book.year, book.quantity))

    def get_all(self):
        rows = self._execute(f"SELECT {_COLUMNS} FROM books ORDER BY book_id", fetch=True)
        return [self._to_book(row) for row in rows]

    def get_by_id(self, book_id):
        rows = self._execute(f"SELECT {_COLUMNS} FROM books WHERE book_id = %s", (book_id,), fetch=True)
        return self._to_book(rows[0]) if rows else None

    def update(self, book):
        query = ("UPDATE books SET title=%s, author=%s, isbn=%s, year=%s, quantity=%s "
                 "WHERE book_id=%s")
        self._execute(query, (book.title, book.author, book.isbn, book.year, book.quantity, book.id))

    def delete(self, book_id):
        self._execute("DELETE FROM books WHERE book_id = %s", (book_id,))
