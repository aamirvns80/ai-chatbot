from chatbot.database import get_connection


class ConversationRepository:
    def create_conversation(self)->int:
        connection = get_connection()
        
        try:
            cursor = connection.cursor()
            cursor.execute("INSERT INTO conversations DEFAULT VALUES")
            
            connection.commit()
            conversation_id = cursor.lastrowid
            return conversation_id
        
        finally:
            connection.close()
            
            
    def add_message(self,
                    conversation_id:int,
                    role:str,
                    content:str)->None:
        connection = get_connection()
        
        try:
            cursor = connection.cursor()
            
            cursor.execute("""
                           INSERT INTO messages(
                               conversation_id,role,content)
                               VALUES(?,?,?)""",(
                                   conversation_id,role,content
                               ))
            
            connection.commit()
        finally:
            connection.close()
            
    def get_messages(
        self,
        conversation_id:int
    )-> list[dict]:
        connection = get_connection()
        
        try:
            cursor = connection.cursor()
            
            cursor.execute("""
                           SELECT role,content FROM messages
                           WHERE conversation_id=?
                           ORDER BY id ASC""",
                           (conversation_id,))
            
            rows = cursor.fetchall()
            messages =[{
                "role":row[0],
                "content":row[1]
            } for row in rows]
            
            return messages
        
        finally:
            connection.close()
            
    def get_all_conversations(self) -> list[dict]:
        connection = get_connection()

        try:
            cursor = connection.cursor()

            cursor.execute("""
                SELECT id, created_at
                FROM conversations
                ORDER BY id DESC
            """)

            rows = cursor.fetchall()

            conversations = [
                {
                    "id": row[0],
                    "created_at": row[1]
                }
                for row in rows
            ]

            return conversations

        finally:
            connection.close()
            
    
    def update_summary(self, conversation_id: int, summary: str) -> None:
        connection = get_connection()
        try:
            cursor = connection.cursor()
            cursor.execute(
                """
                UPDATE conversations
                SET summary = ?
                WHERE id = ?
                """,
                (summary, conversation_id)
            )
            connection.commit()
        finally:
            connection.close()


    def get_summary(self, conversation_id: int) -> str:
        connection = get_connection()
        try:
            cursor = connection.cursor()
            cursor.execute(
                """
                SELECT summary
                FROM conversations
                WHERE id = ?
                """,
                (conversation_id,)
            )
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
                    FROM conversations
                    WHERE id = ?
                )
                ORDER BY id ASC
            """, (conversation_id, conversation_id))

            rows = cursor.fetchall()

            return [
                {
                    "id": row[0],
                    "role": row[1],
                    "content": row[2]
                }
                for row in rows
            ]

        finally:
            connection.close()


    def update_summary_and_checkpoint(
        self,
        conversation_id: int,
        summary: str,
        last_message_id: int
    ) -> None:
        connection = get_connection()

        try:
            cursor = connection.cursor()

            cursor.execute("""
                UPDATE conversations
                SET summary = ?,
                    last_summarized_message_id = ?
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
                SELECT id, role, content
                FROM messages
                WHERE conversation_id = ?
                ORDER BY id DESC
                LIMIT 1
            """, (conversation_id,))

            row = cursor.fetchone()

            if row is None:
                return None

            if row[1] == "user":
                return {
                    "id": row[0],
                    "role": row[1],
                    "content": row[2]
                }

            return None

        finally:
            connection.close()


