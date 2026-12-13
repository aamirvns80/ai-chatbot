
from unittest.mock import Mock

import pytest

from chatbot.engine import ChatEngine


# Helper function: create ChatEngine with mocked LLM
def create_test_engine(conversation_id=None):
    engine = ChatEngine(conversation_id=conversation_id)

    engine.llm_service.generate_response = Mock(
        return_value="Test AI response"
    )

    return engine


# 1. Test ChatEngine initialization
def test_chat_engine_initialization():
    engine = ChatEngine()

    assert engine.processor is not None
    assert engine.repository is not None
    assert engine.llm_service is not None
    assert engine.conversation_id is None


# 2. Test greeting message
def test_conversation_is_created_only_after_first_valid_message():
    engine = create_test_engine()

    assert engine.conversation_id is None

    with pytest.raises(ValueError):
        engine.process_message("   ")

    assert engine.conversation_id is None

    engine.process_message("Hello")

    assert isinstance(engine.conversation_id, int)
    assert engine.repository.get_messages(engine.conversation_id) == [
        {"role": "user", "content": "hello"},
        {"role": "assistant", "content": "Test AI response"},
    ]


def test_process_message_greeting():
    engine = create_test_engine()

    response = engine.process_message("HELLO")

    assert response == "Test AI response"
    engine.llm_service.generate_response.assert_called_once()


# 3. Test gratitude message
def test_process_message_gratitude():
    engine = create_test_engine()

    response = engine.process_message("Thank you")

    assert response == "Test AI response"


# 4. Test goodbye message
def test_process_message_goodbye():
    engine = create_test_engine()

    response = engine.process_message("Goodbye")

    assert response == "Test AI response"


# 5. Test entertainment message
def test_process_message_entertainment():
    engine = create_test_engine()

    response = engine.process_message("Tell me a joke")

    assert response == "Test AI response"


# 6. Test unknown message
def test_process_message_unknown():
    engine = create_test_engine()

    response = engine.process_message("I like blue cars")

    assert response == "Test AI response"


# 7. Test user and assistant messages are stored in SQLite
def test_process_message_stores_user_and_assistant_messages():
    engine = create_test_engine()

    engine.process_message("Hello")

    history = engine.repository.get_messages(
        engine.conversation_id
    )

    assert len(history) == 2

    assert history[0]["role"] == "user"
    assert history[0]["content"] == "hello"

    assert history[1]["role"] == "assistant"
    assert history[1]["content"] == "Test AI response"


# 8. Test multiple messages are stored
def test_process_multiple_messages():
    engine = create_test_engine()

    engine.process_message("Hello")
    engine.process_message("Thank you")

    history = engine.repository.get_messages(
        engine.conversation_id
    )

    assert len(history) == 4

    assert history[0]["role"] == "user"
    assert history[1]["role"] == "assistant"
    assert history[2]["role"] == "user"
    assert history[3]["role"] == "assistant"


# 9. Test empty message validation
def test_empty_message_is_not_stored():
    engine = create_test_engine()

    with pytest.raises(ValueError):
        engine.process_message("")

    history = engine.repository.get_messages(
        engine.conversation_id
    )

    assert history == []

    engine.llm_service.generate_response.assert_not_called()


# 10. Test whitespace message validation
def test_whitespace_message_is_not_stored():
    engine = create_test_engine()

    with pytest.raises(ValueError):
        engine.process_message("   ")

    history = engine.repository.get_messages(
        engine.conversation_id
    )

    assert history == []

    engine.llm_service.generate_response.assert_not_called()


# 11. Test LLM receives conversation history
def test_process_message_passes_history_to_llm():
    engine = create_test_engine()

    engine.process_message("Hello")

    messages = (
        engine.llm_service.generate_response.call_args[0][0]
    )

    # First request contains only the user message
    assert len(messages) == 1
    assert messages[0]["role"] == "user"
    assert messages[0]["content"] == "hello"


# 12. Test previous conversation history is included
def test_process_message_includes_previous_history():
    engine = create_test_engine()

    # This test focuses on conversation history, not persistent memory context.
    engine.memory_retriever.retrieve = Mock(return_value=[])

    captured_messages = []

    def fake_generate_response(messages,summary=""):
        captured_messages.append(
            [message.copy() for message in messages]
        )
        return "Test AI response"

    engine.llm_service.generate_response.side_effect = (
        fake_generate_response
    )

    engine.process_message("My name is Aamir")
    engine.process_message("What is my name?")

    messages = captured_messages[1]

    assert len(messages) == 3

    assert messages[0]["role"] == "user"
    assert messages[0]["content"] == "my name is aamir"

    assert messages[1]["role"] == "assistant"
    assert messages[1]["content"] == "Test AI response"

    assert messages[2]["role"] == "user"
    assert messages[2]["content"] == "what is my name?"


def test_resume_existing_conversation():
    first_engine = create_test_engine()

    # The conversation ID is assigned when the first valid message is sent.
    assert first_engine.conversation_id is None

    first_engine.process_message("My name is Aamir")
    conversation_id = first_engine.conversation_id

    assert isinstance(conversation_id, int)

    second_engine = create_test_engine(
        conversation_id=conversation_id
    )

    messages = second_engine.repository.get_messages(
        conversation_id
    )

    assert messages[0] == {
        "role": "user",
        "content": "my name is aamir"
    }

    assert messages[1] == {
        "role": "assistant",
        "content": "Test AI response"
    }
    
    
    

def test_engine_generates_summary_after_more_than_10_messages():
    engine = create_test_engine()

    engine.llm_service.generate_summary = Mock(
        return_value="User is learning Python."
    )

    # Generate six complete user-assistant exchanges.
    for i in range(6):
        engine.process_message(f"Message {i + 1}")

    # Summary should have been generated.
    engine.llm_service.generate_summary.assert_called_once()

    # Summary should be saved in SQLite.
    summary = engine.repository.get_summary(
        engine.conversation_id
    )

    assert summary == "User is learning Python."

def test_summary_failure_does_not_advance_checkpoint():
    engine = create_test_engine()

    engine.llm_service.generate_summary = Mock(
        side_effect=RuntimeError("Groq API unavailable")
    )

    # Create six complete exchanges.
    for i in range(6):
        if i == 5:
            with pytest.raises(RuntimeError):
                engine.process_message(f"Message {i + 1}")
        else:
            engine.process_message(f"Message {i + 1}")

    # Summary generation failed, so no checkpoint should be saved.
    summary = engine.repository.get_summary(
        engine.conversation_id
    )

    assert summary == ""

    messages = engine.repository.get_unsummarized_messages(
        engine.conversation_id
    )

    assert len(messages) == 12


def test_get_complete_exchange_messages():
    messages = [
        {"id": 1, "role": "user", "content": "Hello"},
        {"id": 2, "role": "assistant", "content": "Hi"},
        {"id": 3, "role": "user", "content": "Explain Python"},
        {"id": 4, "role": "assistant", "content": "Python is a language"},
        {"id": 5, "role": "user", "content": "Give an example"}
    ]

    result = ChatEngine._get_complete_exchange_messages(messages)

    assert [message["id"] for message in result] == [1, 2, 3, 4]


def test_get_complete_exchange_messages_stops_at_invalid_pair():
    messages = [
        {"id": 1, "role": "user", "content": "Hello"},
        {"id": 2, "role": "assistant", "content": "Hi"},
        {"id": 3, "role": "user", "content": "Explain Python"},
        {"id": 4, "role": "user", "content": "Explain loops"},
        {"id": 5, "role": "assistant", "content": "Loops repeat code"}
    ]

    result = ChatEngine._get_complete_exchange_messages(messages)

    assert [message["id"] for message in result] == [1, 2]


def test_get_complete_exchange_messages_handles_empty_list():
    result = ChatEngine._get_complete_exchange_messages([])

    assert result == []


def test_checkpoint_advances_only_to_last_complete_exchange():
    engine = create_test_engine()
    engine.conversation_id = engine.repository.create_conversation()

    # Simulate five messages, including an invalid exchange.
    messages = [
        ("user", "Hello"),
        ("assistant", "Hi"),
        ("user", "Explain Python"),
        ("user", "Explain loops"),
        ("assistant", "Loops repeat code")
    ]

    for role, content in messages:
        engine.repository.add_message(
            engine.conversation_id,
            role,
            content
        )

    # Retrieve messages that have not been summarized.
    unsummarized = engine.repository.get_unsummarized_messages(
        engine.conversation_id
    )

    # Select only complete user-assistant exchanges.
    complete_messages = ChatEngine._get_complete_exchange_messages(
        unsummarized
    )

    assert len(complete_messages) == 2

    assert complete_messages[0]["role"] == "user"
    assert complete_messages[1]["role"] == "assistant"

    # Save the summary and advance the checkpoint.
    engine.repository.update_summary_and_checkpoint(
        engine.conversation_id,
        "User greeted the assistant.",
        complete_messages[-1]["id"]
    )

    # Messages after checkpoint 2 must remain unsummarized.
    remaining_messages = engine.repository.get_unsummarized_messages(
        engine.conversation_id
    )
    assert [message["id"] for message in remaining_messages] == [
    message["id"] for message in unsummarized[2:]
]

    

    assert engine.repository.get_summary(
        engine.conversation_id
    ) == "User greeted the assistant."

def test_engine_rejects_new_message_when_previous_message_is_pending():
    engine = create_test_engine()

    # Create a persisted conversation, then simulate an unanswered message.
    engine.conversation_id = engine.repository.create_conversation()
    engine.repository.add_message(
        engine.conversation_id,
        "user",
        "Previous question"
    )

    with pytest.raises(ValueError, match="previous message"):
        engine.process_message("New question")

    history = engine.repository.get_messages(
        engine.conversation_id
    )

    # The new question must not be saved.
    assert len(history) == 1
    assert history[0]["content"] == "Previous question"

    # LLM must not be called.
    engine.llm_service.generate_response.assert_not_called()
    

def test_retry_pending_message_saves_assistant_response():
    engine = create_test_engine()
    engine.conversation_id = engine.repository.create_conversation()

    engine.repository.add_message(
        engine.conversation_id,
        "user",
        "Explain Python decorators"
    )

    response = engine.retry_pending_message()

    assert response == "Test AI response"

    history = engine.repository.get_messages(
        engine.conversation_id
    )

    assert len(history) == 2
    assert history[0]["role"] == "user"
    assert history[1]["role"] == "assistant"

    engine.llm_service.generate_response.assert_called_once()


def test_retry_pending_message_without_pending_message():
    engine = create_test_engine()

    with pytest.raises(ValueError, match="No pending message"):
        engine.retry_pending_message()

    engine.llm_service.generate_response.assert_not_called()


def test_context_messages_keep_only_latest_five_complete_exchanges():
    engine = create_test_engine()
    engine.conversation_id = engine.repository.create_conversation()

    for i in range(6):
        engine.repository.add_message(
            engine.conversation_id,
            "user",
            f"Question {i + 1}"
        )

        engine.repository.add_message(
            engine.conversation_id,
            "assistant",
            f"Answer {i + 1}"
        )

    messages = engine._get_context_messages()

    assert len(messages) == 10
    assert messages[0]["content"] == "Question 2"
    assert messages[-1]["content"] == "Answer 6"
