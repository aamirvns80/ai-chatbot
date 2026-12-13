
import os
import sqlite3


def get_connection():
    # The application defaults to chatbot.db. Tests can inject an isolated
    # database path through CHATBOT_DB_PATH without touching user data.
    database_path = os.environ.get("CHATBOT_DB_PATH", "chatbot.db")
    connection = sqlite3.connect(database_path)
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def create_tables():
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS conversations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL DEFAULT '',
                summary TEXT NOT NULL DEFAULT '',
                last_summarized_message_id INTEGER NOT NULL DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Check existing conversation columns.
        cursor.execute("PRAGMA table_info(conversations)")
        columns = [column[1] for column in cursor.fetchall()]

        if "title" not in columns:
            cursor.execute("""
                ALTER TABLE conversations
                ADD COLUMN title TEXT NOT NULL DEFAULT ''
            """)

        # Add summary column if missing.
        if "summary" not in columns:
            cursor.execute("""
                ALTER TABLE conversations
                ADD COLUMN summary TEXT NOT NULL DEFAULT ''
            """)

        # Add tracking column if missing.
        if "last_summarized_message_id" not in columns:
            cursor.execute("""
                ALTER TABLE conversations
                ADD COLUMN last_summarized_message_id
                INTEGER NOT NULL DEFAULT 0
            """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                conversation_id INTEGER NOT NULL,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (conversation_id)
                REFERENCES conversations(id)
            )
        """)

        # Persistent user memories are independent of chat history.
        # If the source conversation is deleted, retain the memory and
        # clear only its optional source reference.
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS user_memories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                memory_key TEXT NOT NULL UNIQUE,
                memory_value TEXT NOT NULL,
                category TEXT NOT NULL,
                source_conversation_id INTEGER,
                confidence REAL NOT NULL DEFAULT 1.0
                    CHECK (confidence >= 0.0 AND confidence <= 1.0),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (source_conversation_id)
                    REFERENCES conversations(id)
                    ON DELETE SET NULL
            )
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_user_memories_category
            ON user_memories(category)
        """)

        connection.commit()

    finally:
        connection.close()
