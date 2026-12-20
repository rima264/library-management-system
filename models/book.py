from models.base_model import BaseModel
from utils.validators import optional_text, require_int, require_text


class Book(BaseModel):
    """A book in the library. Attributes are private; setters validate (Encapsulation)."""

    def __init__(self, title, author, isbn, year, quantity, book_id=None):
        super().__init__(book_id)
        self.title = title
        self.author = author
        self.isbn = isbn
        self.year = year
        self.quantity = quantity

    @property
    def title(self):
        return self._title

    @title.setter
    def title(self, value):
        self._title = require_text(value, "Title")

    @property
    def author(self):
        return self._author

    @author.setter
    def author(self, value):
        self._author = require_text(value, "Author", 100)

    @property
    def isbn(self):
        return self._isbn

    @isbn.setter
    def isbn(self, value):
        self._isbn = optional_text(value, 20)

    @property
    def year(self):
        return self._year

    @year.setter
    def year(self, value):
        self._year = require_int(value, "Year", 1000, 2100)

    @property
    def quantity(self):
        return self._quantity

    @quantity.setter
    def quantity(self, value):
        self._quantity = require_int(value, "Quantity", 0)

    def is_available(self):
        return self._quantity > 0

    def __repr__(self):
        return f"Book(id={self.id}, title={self.title!r}, quantity={self.quantity})"
