"""Pytest configuration for isolated SQLite test data.

The test suite must never read or modify the application's chatbot.db.
"""
import os
import shutil
import tempfile


_TEST_DATABASE_DIR = tempfile.mkdtemp(prefix="nova-ai-tests-")
os.environ["CHATBOT_DB_PATH"] = os.path.join(
    _TEST_DATABASE_DIR, "test-chatbot.db"
)


def pytest_unconfigure(config):
    """Remove the temporary test database after the pytest session."""
    shutil.rmtree(_TEST_DATABASE_DIR, ignore_errors=True)
