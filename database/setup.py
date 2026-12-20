"""Creates the database and tables from schema.sql.

Usage:  python -m database.setup
"""
import os
from pathlib import Path

import mysql.connector

from database.connection import DatabaseConnection

SCHEMA_FILE = Path(__file__).with_name("schema.sql")


def initialize_database():
    db_name = os.getenv("DB_NAME", "library_db")
    script = SCHEMA_FILE.read_text(encoding="utf-8").replace("library_db", db_name)
    statements = [s.strip() for s in script.split(";") if s.strip()]

    connection = mysql.connector.connect(
        **DatabaseConnection.settings(include_database=False))
    cursor = connection.cursor()
    try:
        for statement in statements:
            cursor.execute(statement)
        connection.commit()
    finally:
        cursor.close()
        connection.close()


if __name__ == "__main__":
    initialize_database()
    print("Database is ready.")
