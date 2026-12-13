"""Read-only audit of likely automated-test conversations.

This script never deletes or modifies data. It opens chatbot.db in SQLite
read-only mode and reports conversations containing known test placeholders.
"""
import re
import sqlite3
from pathlib import Path


DATABASE_PATH = Path(__file__).resolve().parents[1] / "chatbot.db"

TEST_PATTERNS = (
    re.compile(r"^question\s+\d+$", re.IGNORECASE),
    re.compile(r"^answer\s+\d+$", re.IGNORECASE),
    re.compile(r"^test ai response$", re.IGNORECASE),
    re.compile(r"^hello chatbot$", re.IGNORECASE),
    re.compile(r"^message\s+\d+$", re.IGNORECASE),
)


def looks_like_test_content(content: str) -> bool:
    normalized = " ".join(content.split()).strip()
    return any(pattern.fullmatch(normalized) for pattern in TEST_PATTERNS)


def main() -> None:
    if not DATABASE_PATH.exists():
        raise SystemExit(f"Database not found: {DATABASE_PATH}")

    uri = f"{DATABASE_PATH.as_uri()}?mode=ro"
    connection = sqlite3.connect(uri, uri=True)

    try:
        conversations = connection.execute(
            """
            SELECT id, title
            FROM conversations
            ORDER BY id
            """
        ).fetchall()

        candidates = []
        for conversation_id, title in conversations:
            messages = connection.execute(
                """
                SELECT role, content
                FROM messages
                WHERE conversation_id = ?
                ORDER BY id
                """,
                (conversation_id,),
            ).fetchall()

            if not messages:
                continue

            marked = [
                (role, content)
                for role, content in messages
                if looks_like_test_content(content)
            ]
            if not marked:
                continue

            confidence = (
                "HIGH - all messages match known test placeholders"
                if len(marked) == len(messages)
                else "REVIEW - contains test-like text mixed with other content"
            )
            candidates.append(
                (conversation_id, title or "(untitled)", len(messages),
                 len(marked), confidence, messages)
            )

        print(f"Database: {DATABASE_PATH}")
        print(f"Conversations scanned: {len(conversations)}")
        print(f"Potential candidates: {len(candidates)}")
        print("\nREAD-ONLY AUDIT: no records have been changed.\n")

        for conversation_id, title, total, marked_count, confidence, messages in candidates:
            print("=" * 78)
            print(
                f"ID: {conversation_id} | Title: {title} | "
                f"Messages: {total} | Test-like: {marked_count}"
            )
            print(confidence)
            for role, content in messages[:8]:
                preview = " ".join(content.split())
                if len(preview) > 110:
                    preview = preview[:107] + "..."
                print(f"  {role}: {preview}")
            if len(messages) > 8:
                print(f"  ... and {len(messages) - 8} more messages")

        print("\nNo deletion or database writes were performed.")
    finally:
        connection.close()


if __name__ == "__main__":
    main()
