from models.base_model import BaseModel
from utils.validators import optional_email, optional_phone, require_text

MEMBER_TYPES = ("Student", "Lecturer", "Staff")


class Member(BaseModel):
    """A library member."""

    def __init__(self, name, email, phone, member_type="Student", member_id=None):
        super().__init__(member_id)
        self.name = name
        self.email = email
        self.phone = phone
        self.member_type = member_type

    @property
    def name(self):
        return self._name

    @name.setter
    def name(self, value):
        self._name = require_text(value, "Name", 100)

    @property
    def email(self):
        return self._email

    @email.setter
    def email(self, value):
        self._email = optional_email(value)

    @property
    def phone(self):
        return self._phone

    @phone.setter
    def phone(self, value):
        self._phone = optional_phone(value)

    @property
    def member_type(self):
        return self._member_type

    @member_type.setter
    def member_type(self, value):
        if value not in MEMBER_TYPES:
            raise ValueError(f"Member type must be one of: {', '.join(MEMBER_TYPES)}")
        self._member_type = value

    def __repr__(self):
        return f"Member(id={self.id}, name={self.name!r}, type={self.member_type})"
