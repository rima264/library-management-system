from models.member import Member
from repositories.base_repository import BaseRepository

_COLUMNS = "member_id, name, email, phone, member_type"


class MemberRepository(BaseRepository):
    @staticmethod
    def _to_member(row):
        return Member(row[1], row[2], row[3], row[4], member_id=row[0])

    def add(self, member):
        query = "INSERT INTO members (name, email, phone, member_type) VALUES (%s, %s, %s, %s)"
        return self._execute(query, (member.name, member.email, member.phone, member.member_type))

    def get_all(self):
        rows = self._execute(f"SELECT {_COLUMNS} FROM members ORDER BY member_id", fetch=True)
        return [self._to_member(row) for row in rows]

    def get_by_id(self, member_id):
        rows = self._execute(f"SELECT {_COLUMNS} FROM members WHERE member_id = %s",
                             (member_id,), fetch=True)
        return self._to_member(rows[0]) if rows else None

    def update(self, member):
        query = "UPDATE members SET name=%s, email=%s, phone=%s, member_type=%s WHERE member_id=%s"
        self._execute(query, (member.name, member.email, member.phone, member.member_type, member.id))

    def delete(self, member_id):
        self._execute("DELETE FROM members WHERE member_id = %s", (member_id,))
