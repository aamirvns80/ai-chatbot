
from unittest.mock import Mock

from chatbot.llm_service import LLMService


def test_generate_response_includes_system_prompt():

    service = LLMService()

    expected_response = "Hello! How can I help you?"

    # Mock Groq API response
    service.client.chat.completions.create = Mock(
        return_value=Mock(
            choices=[
                Mock(
                    message=Mock(content=expected_response)
                )
            ]
        )
    )

    messages = [
        {"role": "user", "content": "Hello"}
    ]

    response = service.generate_response(messages)

    # Check returned response
    assert response == expected_response

    # Check system prompt was sent
    call_args = service.client.chat.completions.create.call_args

    sent_messages = call_args.kwargs["messages"]

    assert sent_messages[0]["role"] == "system"
    assert "helpful" in sent_messages[0]["content"].lower()

    # Check user message was preserved
    assert sent_messages[1] == messages[0]

    # Original history must remain unchanged
    assert len(messages) == 1


def test_generate_response_uses_latest_10_messages():
    service = LLMService()

    expected_response = "Test response"

    service.client.chat.completions.create = Mock(
        return_value=Mock(
            choices=[Mock(message=Mock(content=expected_response))]
        )
    )

    messages = [
        {"role": "user", "content": f"Message {i}"}
        for i in range(1, 16)
    ]

    response = service.generate_response(messages)

    call_args = service.client.chat.completions.create.call_args
    sent_messages = call_args.kwargs["messages"]

    assert len(sent_messages) == 11
    assert sent_messages[0]["role"] == "system"
    assert sent_messages[1]["content"] == "Message 6"
    assert sent_messages[-1]["content"] == "Message 15"
    assert response == expected_response


def test_generate_summary():
    service = LLMService()

    expected_summary = "User is learning Python."

    service.client.chat.completions.create = Mock(
        return_value=Mock(
            choices=[
                Mock(message=Mock(content=expected_summary))
            ]
        )
    )

    messages = [
        {"role": "user", "content": "I am learning Python."}
    ]

    summary = service.generate_summary(
        messages,
        existing_summary=""
    )

    assert summary == expected_summary

    call_args = service.client.chat.completions.create.call_args
    sent_messages = call_args.kwargs["messages"]

    assert sent_messages[0]["role"] == "system"
    assert "summarization" in sent_messages[0]["content"].lower()
    
    

def test_generate_summary_includes_existing_summary():
    service = LLMService()

    service.client.chat.completions.create = Mock(
        return_value=Mock(
            choices=[
                Mock(message=Mock(content="Updated summary"))
            ]
        )
    )

    existing_summary = "User is learning Python."
    messages = [
        {"role": "user", "content": "Now I am learning FastAPI."}
    ]

    service.generate_summary(
        messages,
        existing_summary=existing_summary
    )

    call_args = service.client.chat.completions.create.call_args
    sent_messages = call_args.kwargs["messages"]

    summary_request = sent_messages[1]["content"]

    assert existing_summary in summary_request
    assert "learning FastAPI" in summary_request

