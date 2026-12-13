import pytest
from pydantic import ValidationError

from chatbot.memory_extractor import MemoryFact, MemoryExtractionResult


def test_memory_fact_accepts_valid_fact():
    fact = MemoryFact(
        memory_key="career_goal",
        memory_value="Become a Python backend developer",
        category="goal",
        confidence=0.95,
    )

    assert fact.memory_key == "career_goal"
    assert fact.memory_value == "Become a Python backend developer"
    assert fact.category == "goal"
    assert fact.confidence == 0.95


def test_memory_fact_strips_surrounding_whitespace():
    fact = MemoryFact(
        memory_key="  python_level ",
        memory_value="  intermediate ",
        category="skill",
        confidence=0.8,
    )

    assert fact.memory_key == "python_level"
    assert fact.memory_value == "intermediate"


@pytest.mark.parametrize("category", ["profile", "goal", "preference", "project", "skill"])
def test_memory_fact_accepts_supported_categories(category):
    fact = MemoryFact(
        memory_key="some_fact",
        memory_value="Some value",
        category=category,
    )

    assert fact.category == category


def test_memory_fact_rejects_unknown_category():
    with pytest.raises(ValidationError):
        MemoryFact(
            memory_key="some_fact",
            memory_value="Some value",
            category="random",
        )


@pytest.mark.parametrize("confidence", [-0.1, 1.1])
def test_memory_fact_rejects_confidence_outside_range(confidence):
    with pytest.raises(ValidationError):
        MemoryFact(
            memory_key="some_fact",
            memory_value="Some value",
            category="profile",
            confidence=confidence,
        )


@pytest.mark.parametrize(
    "memory_key",
    ["", "   ", "Invalid Key", "bad-key", "bad.key"],
)
def test_memory_fact_rejects_invalid_key(memory_key):
    with pytest.raises(ValidationError):
        MemoryFact(
            memory_key=memory_key,
            memory_value="Some value",
            category="profile",
        )


def test_memory_fact_rejects_empty_value():
    with pytest.raises(ValidationError):
        MemoryFact(
            memory_key="education",
            memory_value="   ",
            category="profile",
        )


def test_extraction_result_defaults_to_empty_memories():
    result = MemoryExtractionResult()

    assert result.memories == []


def test_extraction_result_parses_multiple_facts():
    result = MemoryExtractionResult(
        memories=[
            {
                "memory_key": "education",
                "memory_value": "MCA degree",
                "category": "profile",
                "confidence": 0.95,
            },
            {
                "memory_key": "career_goal",
                "memory_value": "Become a Python backend developer",
                "category": "goal",
                "confidence": 0.9,
            },
        ]
    )

    assert len(result.memories) == 2
    assert result.memories[0].memory_key == "education"
    assert result.memories[1].category == "goal"
