"""Safely delete the approved HIGH-confidence placeholder conversations.

Default mode is a dry run. Execute with --apply only after the backup checks pass.
Only the explicit approved ID allowlist is eligible; REVIEW chats are not touched.
"""
import argparse
import re
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATABASE_PATH = ROOT / "chatbot.db"
BACKUP_PATH = ROOT / "backups" / "chatbot_pre_cleanup_20261213_085931.db"

# Exact IDs approved by the user after reviewing the backup-and-preview report.
APPROVED_IDS = (
    5, 7, 73, 90, 106, 125, 143, 161, 179, 187,
    195, 216, 224, 231, 272, 273, 287, 288, 302, 303,
    317, 318, 333, 334, 349, 350, 353, 360, 375, 376,
    379, 386, 404, 405, 421, 422, 428, 435, 453, 454,
    474, 475, 493, 494, 499, 513, 514, 519, 521, 528,
    546, 547, 552, 609, 616, 622, 629, 647, 648, 653,
)
EXPECTED_CONVERSATIONS = 654
EXPECTED_MESSAGES = 1302
EXPECTED_APPROVED_MESSAGES = 448
EXPECTED_REVIEW_CONVERSATIONS = 284

TEST_PATTERNS = (
    re.compile(r"^question\s+\d+$", re.IGNORECASE),
    re.compile(r"^answer\s+\d+$", re.IGNORECASE),
    re.compile(r"^test ai response$", re.IGNORECASE),
    re.compile(r"^hello chatbot$", re.IGNORECASE),
    re.compile(r"^message\s+\d+$", re.IGNORECASE),
)


def is_placeholder(content):
    normalized = " ".join(content.split()).strip()
    return any(pattern.fullmatch(normalized) for pattern in TEST_PATTERNS)


def connect_readonly(path):
    return sqlite3.connect(f"{path.resolve().as_uri()}?mode=ro", uri=True)


def inspect_database(path):
    connection = connect_readonly(path)
    try:
        integrity = connection.execute("PRAGMA integrity_check").fetchone()[0]
        if integrity != "ok":
            raise RuntimeError(f"SQLite integrity check failed for {path}: {integrity}")
        conversations = connection.execute(
            "SELECT COUNT(*) FROM conversations"
        ).fetchone()[0]
        messages = connection.execute(
            "SELECT COUNT(*) FROM messages"
        ).fetchone()[0]
        review_count = 0
        approved_message_count = 0

        actual_ids = {
            row[0] for row in connection.execute(
                "SELECT id FROM conversations"
            ).fetchall()
        }
        missing = sorted(set(APPROVED_IDS) - actual_ids)
        if missing:
            raise RuntimeError(f"Approved conversation IDs missing: {missing}")

        for conversation_id in APPROVED_IDS:
            rows = connection.execute(
                "SELECT content FROM messages WHERE conversation_id = ?",
                (conversation_id,),
            ).fetchall()
            if not rows:
                raise RuntimeError(
                    f"Approved conversation {conversation_id} has no messages."
                )
            if not all(is_placeholder(row[0]) for row in rows):
                raise RuntimeError(
                    f"Conversation {conversation_id} no longer matches the "
                    "HIGH-confidence placeholder rule. Nothing was deleted."
                )
            approved_message_count += len(rows)

        # Count mixed placeholder/non-placeholder conversations. These are REVIEW.
        for (conversation_id,) in connection.execute(
            "SELECT id FROM conversations"
        ).fetchall():
            if conversation_id in APPROVED_IDS:
                continue
            rows = connection.execute(
                "SELECT content FROM messages WHERE conversation_id = ?",
                (conversation_id,),
            ).fetchall()
            if rows and any(is_placeholder(row[0]) for row in rows) and not all(
                is_placeholder(row[0]) for row in rows
            ):
                review_count += 1

        return conversations, messages, approved_message_count, review_count
    finally:
        connection.close()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--apply",
        action="store_true",
        help="Perform deletion. Without this flag, only validate and preview.",
    )
    args = parser.parse_args()

    if not DATABASE_PATH.is_file():
        raise SystemExit(f"Database not found: {DATABASE_PATH}")
    if not BACKUP_PATH.is_file():
        raise SystemExit(f"Required backup not found: {BACKUP_PATH}")

    backup_counts = inspect_database(BACKUP_PATH)
    if backup_counts[:2] != (EXPECTED_CONVERSATIONS, EXPECTED_MESSAGES):
        raise SystemExit(
            f"Backup counts do not match expected original counts: {backup_counts[:2]}"
        )

    current_counts = inspect_database(DATABASE_PATH)
    expected = (
        EXPECTED_CONVERSATIONS,
        EXPECTED_MESSAGES,
        EXPECTED_APPROVED_MESSAGES,
        EXPECTED_REVIEW_CONVERSATIONS,
    )
    if current_counts != expected:
        raise SystemExit(
            "Current database does not match the reviewed audit. "
            f"Expected {expected}; found {current_counts}. Nothing was deleted."
        )

    print("Backup integrity check:", "PASS")
    print(f"Backup: {BACKUP_PATH}")
    print(f"Approved conversations: {len(APPROVED_IDS)}")
    print(f"Approved messages: {EXPECTED_APPROVED_MESSAGES}")
    print(f"REVIEW conversations preserved: {EXPECTED_REVIEW_CONVERSATIONS}")
    print("Approved IDs:", ", ".join(map(str, APPROVED_IDS)))

    if not args.apply:
        print("\nDRY RUN ONLY — no database changes made.")
        print("After reviewing, run with --apply to execute the approved deletion.")
        return

    connection = sqlite3.connect(DATABASE_PATH)
    try:
        connection.execute("PRAGMA foreign_keys = ON")
        connection.execute("BEGIN IMMEDIATE")
        placeholders = ",".join("?" for _ in APPROVED_IDS)

        deleted_messages = connection.execute(
            f"DELETE FROM messages WHERE conversation_id IN ({placeholders})",
            APPROVED_IDS,
        ).rowcount
        deleted_conversations = connection.execute(
            f"DELETE FROM conversations WHERE id IN ({placeholders})",
            APPROVED_IDS,
        ).rowcount

        if deleted_messages != EXPECTED_APPROVED_MESSAGES:
            raise RuntimeError(
                f"Deleted message count mismatch: {deleted_messages}"
            )
        if deleted_conversations != len(APPROVED_IDS):
            raise RuntimeError(
                f"Deleted conversation count mismatch: {deleted_conversations}"
            )

        remaining_conversations = connection.execute(
            "SELECT COUNT(*) FROM conversations"
        ).fetchone()[0]
        remaining_messages = connection.execute(
            "SELECT COUNT(*) FROM messages"
        ).fetchone()[0]
        if (remaining_conversations, remaining_messages) != (594, 854):
            raise RuntimeError(
                "Post-delete counts mismatch: "
                f"{remaining_conversations} conversations, {remaining_messages} messages"
            )

        connection.commit()
        print("\nDELETION COMPLETE")
        print(f"Deleted conversations: {deleted_conversations}")
        print(f"Deleted messages: {deleted_messages}")
        print(f"Remaining conversations: {remaining_conversations}")
        print(f"Remaining messages: {remaining_messages}")
        print(f"Backup retained at: {BACKUP_PATH}")
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


if __name__ == "__main__":
    main()
