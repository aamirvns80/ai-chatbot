"""Create a verified backup and exact preview of HIGH-confidence test chats.

This script does NOT delete or modify conversations in chatbot.db.
It creates a SQLite backup and a CSV manifest for human review.
"""
import csv
import re
import sqlite3
from datetime import datetime
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DATABASE_PATH = ROOT / "chatbot.db"
BACKUP_DIR = ROOT / "backups"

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
    if not DATABASE_PATH.is_file():
        raise SystemExit(f"Database not found: {DATABASE_PATH}")

    BACKUP_DIR.mkdir(exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_path = BACKUP_DIR / f"chatbot_pre_cleanup_{stamp}.db"
    manifest_path = BACKUP_DIR / f"high_confidence_candidates_{stamp}.csv"

    # SQLite's backup API creates a consistent backup, even if the DB is open.
    source = sqlite3.connect(f"{DATABASE_PATH.as_uri()}?mode=ro", uri=True)
    backup = sqlite3.connect(backup_path)
    try:
        source.backup(backup)
    finally:
        backup.close()
        source.close()

    connection = sqlite3.connect(f"{DATABASE_PATH.as_uri()}?mode=ro", uri=True)
    try:
        total_conversations = connection.execute(
            "SELECT COUNT(*) FROM conversations"
        ).fetchone()[0]
        total_messages = connection.execute(
            "SELECT COUNT(*) FROM messages"
        ).fetchone()[0]

        high_candidates = []
        review_count = 0

        rows = connection.execute(
            "SELECT id, title FROM conversations ORDER BY id"
        ).fetchall()

        for conversation_id, title in rows:
            messages = connection.execute(
                "SELECT role, content FROM messages "
                "WHERE conversation_id = ? ORDER BY id",
                (conversation_id,),
            ).fetchall()

            if not messages:
                continue

            test_like_count = sum(
                looks_like_test_content(content)
                for _, content in messages
            )

            if test_like_count == len(messages):
                high_candidates.append(
                    (conversation_id, title or "", len(messages))
                )
            elif test_like_count:
                review_count += 1

        with manifest_path.open("w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            writer.writerow(["conversation_id", "title", "message_count"])
            writer.writerows(high_candidates)

        print("BACKUP AND PREVIEW COMPLETE — NO CONVERSATIONS DELETED")
        print(f"Backup file: {backup_path}")
        print(f"Candidate manifest: {manifest_path}")
        print(f"Total conversations: {total_conversations}")
        print(f"Total messages: {total_messages}")
        print(f"HIGH-confidence candidates: {len(high_candidates)}")
        print(f"Messages in HIGH-confidence candidates: "
              f"{sum(row[2] for row in high_candidates)}")
        print(f"REVIEW conversations preserved: {review_count}")
        print("\nExact HIGH-confidence conversation IDs:")
        print(", ".join(str(row[0]) for row in high_candidates) or "(none)")
        print("\nCandidate details (ID | title | messages):")
        for conversation_id, title, message_count in high_candidates:
            print(f"{conversation_id} | {title or '(untitled)'} | {message_count}")
    finally:
        connection.close()


if __name__ == "__main__":
    main()
