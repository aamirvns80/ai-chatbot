from chatbot.database import create_tables, get_connection


class MemoryRepository:
    """Store and retrieve persistent user memories in SQLite."""

    def __init__(self) -> None:
        # Ensure the database schema exists before repository operations.
        create_tables()

    def save_memory(
        self,
        memory_key: str,
        memory_value: str,
        category: str,
        source_conversation_id: int | None = None,
        confidence: float = 1.0,
    ) -> None:
        """Insert a memory or update the existing memory with the same key."""
        memory_key = memory_key.strip() if isinstance(memory_key, str) else ""
        memory_value = memory_value.strip() if isinstance(memory_value, str) else ""
        category = category.strip() if isinstance(category, str) else ""

        if not memory_key:
            raise ValueError("memory_key cannot be empty")
        if not memory_value:
            raise ValueError("memory_value cannot be empty")
        if not category:
            raise ValueError("category cannot be empty")
        if not isinstance(confidence, (int, float)) or not 0.0 <= confidence <= 1.0:
            raise ValueError("confidence must be between 0.0 and 1.0")

        connection = get_connection()
        try:
            connection.execute(
                """
                INSERT INTO user_memories (
                    memory_key,
                    memory_value,
                    category,
                    source_conversation_id,
                    confidence
                )
                VALUES (?, ?, ?, ?, ?)
                ON CONFLICT(memory_key) DO UPDATE SET
                    memory_value = excluded.memory_value,
                    category = excluded.category,
                    source_conversation_id = excluded.source_conversation_id,
                    confidence = excluded.confidence,
                    updated_at = CURRENT_TIMESTAMP
                """,
                (
                    memory_key,
                    memory_value,
                    category,
                    source_conversation_id,
                    float(confidence),
                ),
            )
            connection.commit()
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    def get_memory(self, memory_key: str) -> dict | None:
        """Return one memory by key, or None when it does not exist."""
        connection = get_connection()
        try:
            cursor = connection.execute(
                """
                SELECT
                    id,
                    memory_key,
                    memory_value,
                    category,
                    source_conversation_id,
                    confidence,
                    created_at,
                    updated_at
                FROM user_memories
                WHERE memory_key = ?
                """,
                (memory_key,),
            )
            row = cursor.fetchone()
            if row is None:
                return None

            columns = [column[0] for column in cursor.description]
            return dict(zip(columns, row))
        finally:
            connection.close()

    def get_all_memories(self, category: str | None = None) -> list[dict]:
        """Return all memories, optionally filtered by category."""
        connection = get_connection()
        try:
            if category is not None:
                cursor = connection.execute(
                    """
                    SELECT
                        id,
                        memory_key,
                        memory_value,
                        category,
                        source_conversation_id,
                        confidence,
                        created_at,
                        updated_at
                    FROM user_memories
                    WHERE category = ?
                    ORDER BY id ASC
                    """,
                    (category,),
                )
            else:
                cursor = connection.execute(
                    """
                    SELECT
                        id,
                        memory_key,
                        memory_value,
                        category,
                        source_conversation_id,
                        confidence,
                        created_at,
                        updated_at
                    FROM user_memories
                    ORDER BY id ASC
                    """
                )

            columns = [column[0] for column in cursor.description]
            return [dict(zip(columns, row)) for row in cursor.fetchall()]
        finally:
            connection.close()

    def update_memory(
        self,
        memory_key: str,
        memory_value: str,
        confidence: float | None = None,
    ) -> None:
        """Update an existing memory's value and optional confidence."""
        memory_key = memory_key.strip() if isinstance(memory_key, str) else ""
        memory_value = memory_value.strip() if isinstance(memory_value, str) else ""

        if not memory_key:
            raise ValueError("memory_key cannot be empty")
        if not memory_value:
            raise ValueError("memory_value cannot be empty")
        if confidence is not None and (
            not isinstance(confidence, (int, float))
            or not 0.0 <= confidence <= 1.0
        ):
            raise ValueError("confidence must be between 0.0 and 1.0")

        connection = get_connection()
        try:
            if confidence is None:
                cursor = connection.execute(
                    """
                    UPDATE user_memories
                    SET memory_value = ?, updated_at = CURRENT_TIMESTAMP
                    WHERE memory_key = ?
                    """,
                    (memory_value, memory_key),
                )
            else:
                cursor = connection.execute(
                    """
                    UPDATE user_memories
                    SET memory_value = ?,
                        confidence = ?,
                        updated_at = CURRENT_TIMESTAMP
                    WHERE memory_key = ?
                    """,
                    (memory_value, float(confidence), memory_key),
                )

            if cursor.rowcount == 0:
                raise ValueError("Memory not found")

            connection.commit()
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    def delete_memory(self, memory_key: str) -> None:
        """Delete one memory by its unique key."""
        memory_key = memory_key.strip() if isinstance(memory_key, str) else ""
        if not memory_key:
            raise ValueError("memory_key cannot be empty")

        connection = get_connection()
        try:
            cursor = connection.execute(
                "DELETE FROM user_memories WHERE memory_key = ?",
                (memory_key,),
            )
            if cursor.rowcount == 0:
                raise ValueError("Memory not found")

            connection.commit()
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()
