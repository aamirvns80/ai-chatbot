from chatbot.database import create_tables, get_connection


class ConversationRepository:
    def __init__(self) -> None:
        # Ensure schema migrations are applied before any repository query.
        create_tables()

    @staticmethod
    def _make_title(content: str, max_length: int = 48) -> str:
        """Create a readable title from the first user message."""
        title = " ".join(content.split())
        if len(title) > max_length:
            title = title[:max_length - 1].rstrip() + "…"
        return title or "New chat"

    def rename_conversation(self, conversation_id: int, title: str) -> None:
        title = " ".join(title.split()).strip()
        if not title:
            raise ValueError("Conversation title cannot be empty")
        if len(title) > 80:
            raise ValueError("Conversation title cannot exceed 80 characters")
        connection = get_connection()
        try:
            cursor = connection.cursor()
            cursor.execute(
                "UPDATE conversations SET title = ? WHERE id = ?",
                (title, conversation_id),
            )
            if cursor.rowcount == 0:
                raise ValueError("Conversation not found")
            connection.commit()
        finally:
            connection.close()

    def delete_conversation(self, conversation_id: int) -> None:
        connection = get_connection()
        try:
            cursor = connection.cursor()
            cursor.execute(
                "DELETE FROM messages WHERE conversation_id = ?",
                (conversation_id,),
            )
            cursor.execute(
                "DELETE FROM conversations WHERE id = ?",
                (conversation_id,),
            )
            if cursor.rowcount == 0:
                raise ValueError("Conversation not found")
            connection.commit()
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    def get_conversation(self, conversation_id: int) -> dict:
        connection = get_connection()
        try:
            cursor = connection.cursor()
            cursor.execute("""
                SELECT id, title, created_at FROM conversations WHERE id = ?
            """, (conversation_id,))
            row = cursor.fetchone()
            if row is None:
                raise ValueError("Conversation not found")
            return {"id": row[0], "title": row[1], "created_at": row[2]}
        finally:
            connection.close()

    def create_conversation(self)->int:
        connection = get_connection()
        try:
            cursor = connection.cursor()
            cursor.execute("INSERT INTO conversations DEFAULT VALUES")
            connection.commit()
            return cursor.lastrowid
        finally:
            connection.close()

    def add_message(self, conversation_id:int, role:str, content:str)->None:
        connection = get_connection()
        try:
            cursor = connection.cursor()
            cursor.execute("""
                INSERT INTO messages(conversation_id, role, content)
                VALUES(?,?,?)
            """, (conversation_id, role, content))

            if role == "user":
                cursor.execute("""
                    UPDATE conversations
                    SET title = CASE
                        WHEN title = '' THEN ?
                        ELSE title
                    END
                    WHERE id = ?
                      AND NOT EXISTS (
                          SELECT 1 FROM messages
                          WHERE conversation_id = ? AND role = 'user'
                            AND id < ?
                      )
                """, (self._make_title(content), conversation_id,
                      conversation_id, cursor.lastrowid))

            connection.commit()
        finally:
            connection.close()

    def get_messages(self, conversation_id:int) -> list[dict]:
        connection = get_connection()
        try:
            cursor = connection.cursor()
            cursor.execute("""
                SELECT role, content FROM messages
                WHERE conversation_id=? ORDER BY id ASC
            """, (conversation_id,))
            return [
                {"role": row[0], "content": row[1]}
                for row in cursor.fetchall()
            ]
        finally:
            connection.close()

    def get_all_conversations(self) -> list[dict]:
        connection = get_connection()
        try:
            cursor = connection.cursor()
            cursor.execute("""
                SELECT id, title, created_at FROM conversations
                ORDER BY id DESC
            """)
            return [
                {"id": row[0], "title": row[1], "created_at": row[2]}
                for row in cursor.fetchall()
            ]
        finally:
            connection.close()

    def search_conversations(
        self, search_term: str = "", limit: int = 10, offset: int = 0
    ) -> tuple[list[dict], int]:
        """Return a page of conversations matching their ID or message text."""
        if limit < 1 or offset < 0:
            raise ValueError("limit must be positive and offset cannot be negative")

        connection = get_connection()
        try:
            cursor = connection.cursor()
            term = search_term.strip()
            if term:
                pattern = f"%{term}%"
                where_clause = """
                    WHERE CAST(c.id AS TEXT) LIKE ?
                       OR c.title LIKE ? COLLATE NOCASE
                       OR EXISTS (
                           SELECT 1 FROM messages m
                           WHERE m.conversation_id = c.id
                             AND m.content LIKE ? COLLATE NOCASE
                       )
                """
                parameters = (pattern, pattern, pattern)
            else:
                where_clause = ""
                parameters = ()

            cursor.execute(
                f"""
                SELECT COUNT(*) FROM conversations c
                {where_clause}
                """,
                parameters,
            )
            total = cursor.fetchone()[0]

            cursor.execute(
                f"""
                SELECT c.id, c.title, c.created_at
                FROM conversations c
                {where_clause}
                ORDER BY c.id DESC
                LIMIT ? OFFSET ?
                """,
                (*parameters, limit, offset),
            )
            rows = cursor.fetchall()
            conversations = [
                {"id": row[0], "title": row[1], "created_at": row[2]}
                for row in rows
            ]
            return conversations, total
        finally:
            connection.close()

    def update_summary(self, conversation_id: int, summary: str) -> None:
        connection = get_connection()
        try:
            cursor = connection.cursor()
            cursor.execute("""
                UPDATE conversations SET summary = ? WHERE id = ?
            """, (summary, conversation_id))
            connection.commit()
        finally:
            connection.close()

    def get_summary(self, conversation_id: int) -> str:
        connection = get_connection()
        try:
            cursor = connection.cursor()
            cursor.execute("""
                SELECT summary FROM conversations WHERE id = ?
            """, (conversation_id,))
            row = cursor.fetchone()
            if row is None:
                raise ValueError("Conversation not found")
            return row[0]
        finally:
            connection.close()

    def get_unsummarized_messages(self, conversation_id: int) -> list[dict]:
        connection = get_connection()
        try:
            cursor = connection.cursor()
            cursor.execute("""
                SELECT id, role, content
                FROM messages
                WHERE conversation_id = ?
                  AND id > (
                      SELECT last_summarized_message_id
                      FROM conversations WHERE id = ?
                  )
                ORDER BY id ASC
            """, (conversation_id, conversation_id))
            return [
                {"id": row[0], "role": row[1], "content": row[2]}
                for row in cursor.fetchall()
            ]
        finally:
            connection.close()

    def update_summary_and_checkpoint(
        self, conversation_id: int, summary: str, last_message_id: int
    ) -> None:
        connection = get_connection()
        try:
            cursor = connection.cursor()
            cursor.execute("""
                UPDATE conversations
                SET summary = ?, last_summarized_message_id = ?
                WHERE id = ?
            """, (summary, last_message_id, conversation_id))
            if cursor.rowcount == 0:
                raise ValueError("Conversation not found")
            connection.commit()
        finally:
            connection.close()

    def get_pending_user_message(self, conversation_id: int) -> dict | None:
        connection = get_connection()
        try:
            cursor = connection.cursor()
            cursor.execute("""
                SELECT id, role, content FROM messages
                WHERE conversation_id = ?
                ORDER BY id DESC LIMIT 1
            """, (conversation_id,))
            row = cursor.fetchone()
            if row is None or row[1] != "user":
                return None
            return {"id": row[0], "role": row[1], "content": row[2]}
        finally:
            connection.close()
