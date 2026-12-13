import sqlite3

import pytest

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


def test_user_memories_table_is_created_with_expected_columns():
    create_tables()
    connection = get_connection()

    try:
        columns = {
            row[1] for row in connection.execute(
                "PRAGMA table_info(user_memories)"
            ).fetchall()
        }
    finally:
        connection.close()

    assert columns == {
        "id",
        "memory_key",
        "memory_value",
        "category",
        "source_conversation_id",
        "confidence",
        "created_at",
        "updated_at",
    }


def test_user_memory_source_conversation_uses_set_null_on_delete():
    create_tables()
    connection = get_connection()

    try:
        cursor = connection.cursor()
        cursor.execute("INSERT INTO conversations DEFAULT VALUES")
        conversation_id = cursor.lastrowid

        cursor.execute(
            """
            INSERT INTO user_memories (
                memory_key, memory_value, category,
                source_conversation_id, confidence
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            ("career_goal", "Python backend developer", "goal",
             conversation_id, 0.95),
        )
        connection.commit()

        cursor.execute(
            "DELETE FROM conversations WHERE id = ?",
            (conversation_id,),
        )
        connection.commit()

        memory = cursor.execute(
            """
            SELECT memory_key, memory_value, source_conversation_id
            FROM user_memories WHERE memory_key = ?
            """,
            ("career_goal",),
        ).fetchone()
    finally:
        connection.close()

    assert memory == (
        "career_goal",
        "Python backend developer",
        None,
    )


def test_user_memory_confidence_must_be_between_zero_and_one():
    create_tables()
    connection = get_connection()

    try:
        with pytest.raises(sqlite3.IntegrityError):
            connection.execute(
                """
                INSERT INTO user_memories (
                    memory_key, memory_value, category, confidence
                )
                VALUES (?, ?, ?, ?)
                """,
                ("invalid_confidence", "example", "profile", 1.5),
            )
    finally:
        connection.close()
