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



def test_process_message_extracts_and_saves_high_confidence_user_facts(monkeypatch):
    from types import SimpleNamespace
    import chatbot.engine as engine_module

    extractor = Mock()
    extractor.extract.return_value = SimpleNamespace(
        memories=[
            SimpleNamespace(
                memory_key="career_goal",
                memory_value="Become a Python backend developer",
                category="goal",
                confidence=0.95,
            ),
            SimpleNamespace(
                memory_key="possible_preference",
                memory_value="Prefers dark mode",
                category="preference",
                confidence=0.65,
            ),
        ]
    )
    memory_repository = Mock()
    monkeypatch.setattr(
        engine_module, "MemoryExtractor", Mock(return_value=extractor)
    )
    monkeypatch.setattr(
        engine_module, "MemoryRepository", Mock(return_value=memory_repository)
    )

    engine = create_test_engine()
    response = engine.process_message("I want to become a Python backend developer.")

    assert response == "Test AI response"
    extractor.extract.assert_called_once_with([
        {
            "role": "user",
            "content": "i want to become a python backend developer.",
        },
        {"role": "assistant", "content": "Test AI response"},
    ])
    memory_repository.save_memory.assert_called_once_with(
        memory_key="career_goal",
        memory_value="Become a Python backend developer",
        category="goal",
        source_conversation_id=engine.conversation_id,
        confidence=0.95,
    )


def test_memory_extraction_happens_after_assistant_response_is_saved(monkeypatch):
    from types import SimpleNamespace
    import chatbot.engine as engine_module

    engine = create_test_engine()
    observed = {}

    class FakeExtractor:
        def extract(self, messages):
            observed["history"] = engine.repository.get_messages(
                engine.conversation_id
            )
            return SimpleNamespace(memories=[])

    monkeypatch.setattr(engine_module, "MemoryExtractor", FakeExtractor)

    engine.process_message("I am learning Python.")

    assert observed["history"] == [
        {"role": "user", "content": "i am learning python."},
        {"role": "assistant", "content": "Test AI response"},
    ]


def test_memory_extraction_failure_does_not_block_chat_response(monkeypatch):
    import chatbot.engine as engine_module

    extractor = Mock()
    extractor.extract.side_effect = RuntimeError("Groq unavailable")
    monkeypatch.setattr(
        engine_module, "MemoryExtractor", Mock(return_value=extractor)
    )

    engine = create_test_engine()

    assert engine.process_message("I am learning Python.") == "Test AI response"
    engine.llm_service.generate_response.assert_called_once()


def test_memory_save_failure_does_not_block_chat_response(monkeypatch):
    from types import SimpleNamespace
    import chatbot.engine as engine_module

    extractor = Mock()
    extractor.extract.return_value = SimpleNamespace(
        memories=[
            SimpleNamespace(
                memory_key="learning_goal",
                memory_value="Learn Python",
                category="goal",
                confidence=0.95,
            )
        ]
    )
    memory_repository = Mock()
    memory_repository.save_memory.side_effect = RuntimeError("SQLite unavailable")
    monkeypatch.setattr(
        engine_module, "MemoryExtractor", Mock(return_value=extractor)
    )
    monkeypatch.setattr(
        engine_module, "MemoryRepository", Mock(return_value=memory_repository)
    )

    engine = create_test_engine()

    assert engine.process_message("I want to learn Python.") == "Test AI response"
    engine.llm_service.generate_response.assert_called_once()


def test_retry_pending_message_also_extracts_completed_exchange(monkeypatch):
    from types import SimpleNamespace
    import chatbot.engine as engine_module

    extractor = Mock()
    extractor.extract.return_value = SimpleNamespace(memories=[]
    )
    monkeypatch.setattr(
        engine_module, "MemoryExtractor", Mock(return_value=extractor)
    )

    engine = create_test_engine()
    engine.conversation_id = engine.repository.create_conversation()
    engine.repository.add_message(
        engine.conversation_id, "user", "I am learning FastAPI"
    )

    engine.retry_pending_message()

    extractor.extract.assert_called_once_with([
        {"role": "user", "content": "I am learning FastAPI"},
        {"role": "assistant", "content": "Test AI response"},
    ])



def test_memory_persists_and_is_retrieved_across_separate_conversations(monkeypatch):
    from types import SimpleNamespace

    import chatbot.engine as engine_module
    from chatbot.memory_repository import MemoryRepository

    extractor = Mock()
    extractor.extract.side_effect = [
        SimpleNamespace(
            memories=[
                SimpleNamespace(
                    memory_key="cross_chat_python_goal",
                    memory_value="Become a Python backend engineer",
                    category="goal",
                    confidence=0.95,
                )
            ]
        ),
        SimpleNamespace(memories=[]),
    ]
    monkeypatch.setattr(
        engine_module, "MemoryExtractor", Mock(return_value=extractor)
    )

    # Conversation A: the user shares a goal, which is extracted into SQLite.
    first_engine = create_test_engine()
    first_engine.process_message("I want to become a Python backend engineer.")
    first_conversation_id = first_engine.conversation_id

    saved_memory = MemoryRepository().get_memory("cross_chat_python_goal")
    assert saved_memory is not None
    assert saved_memory["memory_value"] == "Become a Python backend engineer"
    assert saved_memory["category"] == "goal"
    assert saved_memory["source_conversation_id"] == first_conversation_id

    # Conversation B: a fresh engine retrieves the saved fact for a related query.
    second_engine = create_test_engine()
    second_engine.process_message("How can I become a Python backend engineer?")
    second_conversation_id = second_engine.conversation_id

    assert second_conversation_id != first_conversation_id
    messages = second_engine.llm_service.generate_response.call_args.args[0]
    assert messages[0]["role"] == "system"
    assert messages[0]["content"].startswith(
        "Relevant saved user memories (use as context, not as guaranteed truth):"
    )
    assert (
        "- [goal] cross_chat_python_goal: Become a Python backend engineer"
        in messages[0]["content"].splitlines()
    )

    # The empty extraction in Conversation B must not overwrite the original source.
    saved_memory_after_second_chat = MemoryRepository().get_memory(
        "cross_chat_python_goal"
    )
    assert (
        saved_memory_after_second_chat["source_conversation_id"]
        == first_conversation_id
    )
