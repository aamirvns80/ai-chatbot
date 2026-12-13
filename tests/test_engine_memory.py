from unittest.mock import Mock

import pytest

from chatbot.engine import ChatEngine


def create_test_engine(conversation_id=None):
    engine = ChatEngine(conversation_id=conversation_id)
    engine.llm_service.generate_response = Mock(return_value="Test AI response")
    return engine


def test_chat_engine_retrieves_persistent_memories_for_new_conversation():
    engine = create_test_engine()
    engine.memory_retriever = Mock()
    engine.memory_retriever.retrieve.return_value = [
        {
            "memory_key": "career_goal",
            "memory_value": "Become a Python backend developer",
            "category": "goal",
            "confidence": 0.95,
        }
    ]

    engine.process_message("What career goal did I tell you?")

    engine.memory_retriever.retrieve.assert_called_once_with(
        "what career goal did i tell you?"
    )
    messages = engine.llm_service.generate_response.call_args.args[0]
    assert messages[0] == {
        "role": "system",
        "content": (
            "Relevant saved user memories (use as context, not as guaranteed truth):\n"
            "- [goal] career_goal: Become a Python backend developer"
        ),
    }
    assert messages[-1] == {
        "role": "user",
        "content": "what career goal did i tell you?",
    }


def test_chat_engine_does_not_add_memory_context_when_no_memories_match():
    engine = create_test_engine()
    engine.memory_retriever = Mock()
    engine.memory_retriever.retrieve.return_value = []

    engine.process_message("Tell me a joke")

    messages = engine.llm_service.generate_response.call_args.args[0]
    assert all(message["role"] != "system" for message in messages)


def test_chat_engine_uses_memory_retriever_by_default():
    engine = create_test_engine()

    assert engine.memory_retriever is not None
    assert hasattr(engine.memory_retriever, "retrieve")


def test_memory_retrieval_failure_does_not_block_chat_response():
    engine = create_test_engine()
    engine.memory_retriever = Mock()
    engine.memory_retriever.retrieve.side_effect = RuntimeError(
        "Memory database unavailable"
    )

    response = engine.process_message("Hello")

    assert response == "Test AI response"
    engine.llm_service.generate_response.assert_called_once()
