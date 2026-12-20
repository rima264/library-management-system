"""Repository pattern - the abstract base.

A repository hides ALL SQL from the rest of the application. The controller
only calls add / get_all / get_by_id / update / delete and never knows that
MySQL is underneath (Abstraction).
"""
from abc import ABC, abstractmethod

from mysql.connector import Error as MySQLError
from mysql.connector import IntegrityError

from database.connection import DatabaseConnection
from utils.exceptions import DatabaseError


class BaseRepository(ABC):
    def __init__(self):
        self._db = DatabaseConnection()

    # ---- the contract every repository must fulfil -------------------------
    @abstractmethod
    def add(self, entity):
        """Insert the entity and return its new id."""

    @abstractmethod
    def get_all(self):
        """Return a list of all entities."""

    @abstractmethod
    def get_by_id(self, entity_id):
        """Return one entity or None."""

    @abstractmethod
    def update(self, entity):
        """Save the changes of an existing entity."""

    @abstractmethod
    def delete(self, entity_id):
        """Delete the entity with this id."""

    # ---- shared helper: the only place that talks to the database ----------
    def _execute(self, query, params=(), fetch=False):
        try:
            connection = self._db.get_connection()
            cursor = connection.cursor()
            try:
                cursor.execute(query, params)
                if fetch:
                    return cursor.fetchall()
                connection.commit()
                return cursor.lastrowid
            except Exception:
                connection.rollback()
                raise
            finally:
                cursor.close()
        except IntegrityError:
            raise DatabaseError(
                "This value already exists, or the record is linked to other records."
            ) from None
        except MySQLError as error:
            raise DatabaseError(f"Database error: {error}") from None
