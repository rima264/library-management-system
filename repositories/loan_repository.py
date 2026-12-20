from models.loan import Loan
from repositories.base_repository import BaseRepository

# JOIN so the UI can show the book title and member name, not just ids.
_SELECT = """
    SELECT l.loan_id, l.book_id, l.member_id, l.date_borrowed, l.date_due,
           l.returned, l.date_returned, b.title, m.name
    FROM loans l
    JOIN books b   ON b.book_id   = l.book_id
    JOIN members m ON m.member_id = l.member_id
"""


class LoanRepository(BaseRepository):
    @staticmethod
    def _to_loan(row):
        return Loan(row[1], row[2], row[3], row[4], returned=bool(row[5]), date_returned=row[6],
                    loan_id=row[0], book_title=row[7], member_name=row[8])

    def add(self, loan):
        query = ("INSERT INTO loans (book_id, member_id, date_borrowed, date_due, returned, date_returned) "
                 "VALUES (%s, %s, %s, %s, %s, %s)")
        return self._execute(query, (loan.book_id, loan.member_id, loan.date_borrowed,
                                     loan.date_due, loan.returned, loan.date_returned))

    def get_all(self):
        rows = self._execute(_SELECT + " ORDER BY l.loan_id DESC", fetch=True)
        return [self._to_loan(row) for row in rows]

    def get_by_id(self, loan_id):
        rows = self._execute(_SELECT + " WHERE l.loan_id = %s", (loan_id,), fetch=True)
        return self._to_loan(rows[0]) if rows else None

    def update(self, loan):
        query = "UPDATE loans SET date_due=%s, returned=%s, date_returned=%s WHERE loan_id=%s"
        self._execute(query, (loan.date_due, loan.returned, loan.date_returned, loan.id))

    def delete(self, loan_id):
        self._execute("DELETE FROM loans WHERE loan_id = %s", (loan_id,))
