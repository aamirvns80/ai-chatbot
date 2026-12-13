import pytest

from chatbot.memory_repository import MemoryRepository
from chatbot.memory_retriever import MemoryRetriever


def create_retriever():
    repository = MemoryRepository()
    repository.save_memory(
        "career_goal",
        "Become a Python backend developer",
        "goal",
        confidence=0.95,
    )
    repository.save_memory(
        "python_level",
        "Intermediate Python programming",
        "skill",
        confidence=0.9,
    )
    repository.save_memory(
        "location",
        "Lives in Lucknow",
        "profile",
        confidence=1.0,
    )
    return MemoryRetriever(repository=repository)


def test_retrieve_returns_memories_matching_query():
    retriever = create_retriever()

    results = retriever.retrieve("What is my Python career goal?")

    keys = [memory["memory_key"] for memory in results]
    assert "career_goal" in keys
    assert "python_level" in keys
    assert "location" not in keys


def test_retrieve_ranks_more_relevant_memory_first():
    retriever = create_retriever()

    results = retriever.retrieve("Python backend developer career goal")

    assert results[0]["memory_key"] == "career_goal"


def test_retrieve_respects_result_limit():
    retriever = create_retriever()

    results = retriever.retrieve("Python", limit=1)

    assert len(results) == 1


@pytest.mark.parametrize("query", ["", "   ", None])
def test_retrieve_returns_empty_for_blank_query(query):
    retriever = create_retriever()

    assert retriever.retrieve(query) == []


def test_retrieve_returns_empty_when_no_memory_matches():
    retriever = create_retriever()

    assert retriever.retrieve("favorite football team") == []


def test_retrieve_rejects_non_positive_limit():
    retriever = create_retriever()

    with pytest.raises(ValueError, match="limit"):
        retriever.retrieve("Python", limit=0)
