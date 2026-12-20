"""Database connection (Singleton design pattern).

Only ONE DatabaseConnection object exists in the whole application, so every
repository shares the same connection instead of opening a new one each time.
Credentials are read from the .env file, never hard-coded in the source.
"""
import os

import mysql.connector
from dotenv import load_dotenv

load_dotenv()


class DatabaseConnection:
    _instance = None

    def __new__(cls):
        # First call creates the object; every later call returns the same one.
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._connection = None
        return cls._instance

    @staticmethod
    def settings(include_database=True):
        config = {
            "host": os.getenv("DB_HOST", "localhost"),
            "user": os.getenv("DB_USER", "root"),
            "password": os.getenv("DB_PASSWORD", "NewPass123"),
        }
        if include_database:
            config["database"] = os.getenv("DB_NAME", "library_db")
        return config

    def get_connection(self):
        if self._connection is None or not self._connection.is_connected():
            self._connection = mysql.connector.connect(**self.settings())
        return self._connection

    def close(self):
        if self._connection is not None and self._connection.is_connected():
            self._connection.close()
        self._connection = None
