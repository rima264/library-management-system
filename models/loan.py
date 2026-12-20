from datetime import date

from models.base_model import BaseModel


class Loan(BaseModel):
    """One borrowing of a book by a member. Also knows how to calculate its own fine."""

    FINE_PER_DAY = 5  # currency units for every late day

    def __init__(self, book_id, member_id, date_borrowed, date_due, returned=False,
                 date_returned=None, loan_id=None, book_title="", member_name=""):
        super().__init__(loan_id)
        self.book_id = book_id
        self.member_id = member_id
        self.date_borrowed = date_borrowed
        self.date_due = date_due
        self.returned = returned
        self.date_returned = date_returned
        # Display-only fields filled by the repository JOIN
        self.book_title = book_title
        self.member_name = member_name

    @property
    def date_due(self):
        return self._date_due

    @date_due.setter
    def date_due(self, value):
        if value < self.date_borrowed:
            raise ValueError("Due date cannot be before the borrow date")
        self._date_due = value

    def days_late(self, today=None):
        end_date = self.date_returned if self.returned else (today or date.today())
        return max(0, (end_date - self.date_due).days)

    def calculate_fine(self, today=None):
        return self.days_late(today) * self.FINE_PER_DAY

    def status(self, today=None):
        if self.returned:
            return "Returned"
        return "Overdue" if self.days_late(today) > 0 else "Active"

    def __repr__(self):
        return f"Loan(id={self.id}, book={self.book_id}, member={self.member_id}, {self.status()})"
