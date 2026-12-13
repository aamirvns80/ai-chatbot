import sqlite3

from chatbot.database import create_tables, get_connection


def test_database_connection():
    connection = get_connection()

    assert isinstance(connection, sqlite3.Connection)

    connection.close()
    
    
def test_foreign_keys_enabled():
    connection = get_connection()

    result = connection.execute(
        "PRAGMA foreign_keys"
    ).fetchone()

    assert result[0] == 1

    connection.close()