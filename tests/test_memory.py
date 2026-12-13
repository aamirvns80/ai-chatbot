from chatbot.memory import ConversationMemory


def test_add_message():
    memory = ConversationMemory()

    memory.add_message("user", "Hello")

    assert memory.get_history() == [
        {"role": "user", "content": "Hello"}
    ]


def test_get_history():
    memory = ConversationMemory()

    memory.add_message("user", "Hello")
    memory.add_message("assistant", "Hi!")

    assert len(memory.get_history()) == 2


def test_clear_history():
    memory = ConversationMemory()

    memory.add_message("user", "Hello")
    memory.clear_history()

    assert memory.get_history() == []