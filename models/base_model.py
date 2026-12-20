class BaseModel:
    """Parent of every entity: owns the database id (Inheritance)."""

    def __init__(self, entity_id=None):
        self._id = entity_id

    @property
    def id(self):
        return self._id

    @id.setter
    def id(self, value):
        self._id = value
