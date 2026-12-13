import pytest

from chatbot.conversation_repository import ConversationRepository


def test_conversation_repository():
    repository = ConversationRepository()
    conversation_id = repository.create_conversation()
    assert isinstance(conversation_id, int)
    assert conversation_id > 0
    
from chatbot.database import get_connection


def test_add_message():
    repository = ConversationRepository()

    conversation_id = repository.create_conversation()

    repository.add_message(
        conversation_id,
        "user",
        "Hello chatbot"
    )

    connection = get_connection()

    try:
        result = connection.execute(
            """
            SELECT conversation_id, role, content
            FROM messages
            WHERE conversation_id = ?
            """,
            (conversation_id,)
        ).fetchone()

    finally:
        connection.close()

    assert result == (
        conversation_id,
        "user",
        "Hello chatbot"
    )
    
def test_get_messages():
    repository = ConversationRepository()

    conversation_id = repository.create_conversation()

    repository.add_message(
        conversation_id, "user", "Hello"
    )

    repository.add_message(
        conversation_id, "assistant", "Hello! How can I help?"
    )

    messages = repository.get_messages(conversation_id)

    assert messages == [
        {"role": "user", "content": "Hello"},
        {
            "role": "assistant",
            "content": "Hello! How can I help?"
        }
    ]
    
def test_get_all_conversations():
    repository = ConversationRepository()

    first_id = repository.create_conversation()
    second_id = repository.create_conversation()

    conversations = repository.get_all_conversations()

    assert isinstance(conversations, list)
    assert len(conversations) >= 2

    conversation_ids = [
        conversation["id"]
        for conversation in conversations
    ]

    assert second_id in conversation_ids
    assert first_id in conversation_ids

    # Newest conversation should appear first
    assert conversation_ids.index(second_id) < conversation_ids.index(first_id)
    
    

def test_update_and_get_summary():
    repository = ConversationRepository()
    conversation_id = repository.create_conversation()

    expected_summary = "User is learning Python and FastAPI."

    repository.update_summary(conversation_id, expected_summary)

    actual_summary = repository.get_summary(conversation_id)

    assert actual_summary == expected_summary


def test_summaries_are_separate_between_conversations():
    repository = ConversationRepository()

    first_id = repository.create_conversation()
    second_id = repository.create_conversation()

    repository.update_summary(first_id, "Learning Python")
    repository.update_summary(second_id, "Learning Java")

    assert repository.get_summary(first_id) == "Learning Python"
    assert repository.get_summary(second_id) == "Learning Java"


def test_get_summary_for_nonexistent_conversation():
    repository = ConversationRepository()

    nonexistent_id = 999999999

    with pytest.raises(ValueError, match="Conversation not found"):
        repository.get_summary(nonexistent_id)


def test_get_unsummarized_messages():
    repository = ConversationRepository()
    conversation_id = repository.create_conversation()

    repository.add_message(conversation_id, "user", "Message 1")
    repository.add_message(conversation_id, "assistant", "Message 2")
    repository.add_message(conversation_id, "user", "Message 3")

    messages = repository.get_unsummarized_messages(conversation_id)

    assert len(messages) == 3
    assert messages[0]["content"] == "Message 1"
    assert messages[0]["id"] > 0
    assert messages[2]["content"] == "Message 3"


def test_update_summary_and_checkpoint():
    repository = ConversationRepository()
    conversation_id = repository.create_conversation()

    repository.add_message(conversation_id, "user", "Hello")
    repository.add_message(conversation_id, "assistant", "Hi!")

    messages = repository.get_unsummarized_messages(conversation_id)
    last_message_id = messages[-1]["id"]

    repository.update_summary_and_checkpoint(
        conversation_id,
        "User greeted the assistant.",
        last_message_id
    )

    assert repository.get_summary(conversation_id) == (
        "User greeted the assistant."
    )

    remaining = repository.get_unsummarized_messages(conversation_id)
    assert remaining == []


def test_update_summary_and_checkpoint_nonexistent_conversation():
    repository = ConversationRepository()

    with pytest.raises(ValueError, match="Conversation not found"):
        repository.update_summary_and_checkpoint(
            999999999,
            "Test summary",
            10
        )
        
        

def test_get_pending_user_message_returns_none_for_empty_conversation():
    repository = ConversationRepository()
    conversation_id = repository.create_conversation()

    result = repository.get_pending_user_message(conversation_id)

    assert result is None


def test_get_pending_user_message_returns_none_after_completed_exchange():
    repository = ConversationRepository()
    conversation_id = repository.create_conversation()

    repository.add_message(conversation_id, "user", "Hello")
    repository.add_message(conversation_id, "assistant", "Hi!")

    result = repository.get_pending_user_message(conversation_id)

    assert result is None


def test_get_pending_user_message_returns_unanswered_user_message():
    repository = ConversationRepository()
    conversation_id = repository.create_conversation()

    repository.add_message(conversation_id, "user", "Hello")
    repository.add_message(conversation_id, "assistant", "Hi!")
    repository.add_message(conversation_id, "user", "Explain Python")

    result = repository.get_pending_user_message(conversation_id)

    assert result is not None
    assert result["role"] == "user"
    assert result["content"] == "Explain Python"


