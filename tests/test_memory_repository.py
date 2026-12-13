import pytest

from chatbot.conversation_repository import ConversationRepository
from chatbot.memory_repository import MemoryRepository


def test_save_and_get_memory():
    repository = MemoryRepository()

    repository.save_memory(
        memory_key="learning_goal",
        memory_value="Become a Python backend developer",
        category="goal",
    )

    memory = repository.get_memory("learning_goal")

    assert memory is not None
    assert memory["memory_key"] == "learning_goal"
    assert memory["memory_value"] == "Become a Python backend developer"
    assert memory["category"] == "goal"
    assert memory["confidence"] == 1.0


def test_saving_existing_key_updates_memory_instead_of_duplicating():
    repository = MemoryRepository()

    repository.save_memory("python_level", "beginner", "skill")
    repository.save_memory("python_level", "intermediate", "skill", confidence=0.9)

    memories = repository.get_all_memories()

    assert len([item for item in memories if item["memory_key"] == "python_level"]) == 1
    assert repository.get_memory("python_level")["memory_value"] == "intermediate"
    assert repository.get_memory("python_level")["confidence"] == 0.9


def test_get_all_memories_can_filter_by_category():
    repository = MemoryRepository()
    repository.save_memory("python_level", "intermediate", "skill")
    repository.save_memory("learning_goal", "Backend developer", "goal")

    skills = repository.get_all_memories(category="skill")

    assert len(skills) == 1
    assert skills[0]["memory_key"] == "python_level"


def test_update_memory_changes_existing_record():
    repository = MemoryRepository()
    repository.save_memory("python_level", "beginner", "skill")

    repository.update_memory(
        "python_level",
        memory_value="intermediate",
        confidence=0.85,
    )

    memory = repository.get_memory("python_level")
    assert memory["memory_value"] == "intermediate"
    assert memory["confidence"] == 0.85


def test_update_memory_raises_for_missing_key():
    repository = MemoryRepository()

    with pytest.raises(ValueError, match="Memory not found"):
        repository.update_memory("missing", memory_value="value")


def test_delete_memory_removes_record():
    repository = MemoryRepository()
    repository.save_memory("temporary_fact", "temporary", "profile")

    repository.delete_memory("temporary_fact")

    assert repository.get_memory("temporary_fact") is None


def test_save_memory_can_reference_source_conversation():
    repository = MemoryRepository()
    conversation_repository = ConversationRepository()
    conversation_id = conversation_repository.create_conversation()

    repository.save_memory(
        "learning_goal",
        "Become a Python backend developer",
        "goal",
        source_conversation_id=conversation_id,
    )

    memory = repository.get_memory("learning_goal")
    assert memory["source_conversation_id"] == conversation_id


@pytest.mark.parametrize(
    "memory_key,memory_value,category",
    [
        ("", "value", "profile"),
        ("key", "", "profile"),
        ("key", "value", ""),
    ],
)
def test_save_memory_rejects_empty_required_fields(
    memory_key, memory_value, category
):
    repository = MemoryRepository()

    with pytest.raises(ValueError):
        repository.save_memory(memory_key, memory_value, category)


@pytest.mark.parametrize("confidence", [-0.1, 1.1])
def test_save_memory_rejects_invalid_confidence(confidence):
    repository = MemoryRepository()

    with pytest.raises(ValueError, match="confidence"):
        repository.save_memory("key", "value", "profile", confidence=confidence)
