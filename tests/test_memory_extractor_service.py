import json
from unittest.mock import Mock

import pytest
from pydantic import ValidationError

from chatbot.memory_extractor import MemoryExtractor


def make_extractor_response(payload):
    return Mock(
        choices=[
            Mock(
                message=Mock(content=json.dumps(payload))
            )
        ]
    )


def test_extract_returns_validated_memories():
    client = Mock()
    client.chat.completions.create.return_value = make_extractor_response(
        {
            "memories": [
                {
                    "memory_key": "career_goal",
                    "memory_value": "Become a Python backend developer",
                    "category": "goal",
                    "confidence": 0.95,
                }
            ]
        }
    )
    extractor = MemoryExtractor(client=client)

    result = extractor.extract(
        [{"role": "user", "content": "I want to become a Python backend developer."}]
    )

    assert len(result.memories) == 1
    assert result.memories[0].memory_key == "career_goal"
    assert result.memories[0].category == "goal"


def test_extract_returns_empty_result_when_no_facts_found():
    client = Mock()
    client.chat.completions.create.return_value = make_extractor_response(
        {"memories": []}
    )
    extractor = MemoryExtractor(client=client)

    result = extractor.extract(
        [{"role": "user", "content": "Hi there!"}]
    )

    assert result.memories == []


def test_extract_requests_json_response_format():
    client = Mock()
    client.chat.completions.create.return_value = make_extractor_response(
        {"memories": []}
    )
    extractor = MemoryExtractor(client=client)

    extractor.extract([{"role": "user", "content": "Hello"}])

    kwargs = client.chat.completions.create.call_args.kwargs
    assert kwargs["response_format"] == {"type": "json_object"}


def test_extract_prompt_requires_user_supported_facts():
    client = Mock()
    client.chat.completions.create.return_value = make_extractor_response(
        {"memories": []}
    )
    extractor = MemoryExtractor(client=client)

    extractor.extract(
        [
            {"role": "user", "content": "I am learning Python."},
            {"role": "assistant", "content": "You might become a developer."},
        ]
    )

    kwargs = client.chat.completions.create.call_args.kwargs
    prompt = kwargs["messages"][0]["content"].lower()
    assert "user" in prompt
    assert "assistant" in prompt
    assert "password" in prompt


def test_extract_rejects_invalid_model_output():
    client = Mock()
    client.chat.completions.create.return_value = make_extractor_response(
        {
            "memories": [
                {
                    "memory_key": "bad-key",
                    "memory_value": "Value",
                    "category": "unknown",
                    "confidence": 1.5,
                }
            ]
        }
    )
    extractor = MemoryExtractor(client=client)

    with pytest.raises(ValidationError):
        extractor.extract([{"role": "user", "content": "Some fact"}])


def test_extract_rejects_invalid_json():
    client = Mock()
    client.chat.completions.create.return_value = Mock(
        choices=[Mock(message=Mock(content="not json"))]
    )
    extractor = MemoryExtractor(client=client)

    with pytest.raises(ValueError, match="valid JSON"):
        extractor.extract([{"role": "user", "content": "Some fact"}])
