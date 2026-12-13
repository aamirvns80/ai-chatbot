
from chatbot.response_generator import ResponseGenerator


def test_greeting_response():
    generator = ResponseGenerator()
    assert generator.generate_response("greeting") == "Hello! How can I help you?"


def test_information_response():
    generator = ResponseGenerator()
    assert generator.generate_response("information") == "Sure! What would you like to know?"


def test_gratitude_response():
    generator = ResponseGenerator()
    assert generator.generate_response("gratitude") == "You're welcome!"


def test_goodbye_response():
    generator = ResponseGenerator()
    assert generator.generate_response("goodbye") == "Goodbye! Have a great day!"


def test_entertainment_response():
    generator = ResponseGenerator()
    assert generator.generate_response("entertainment") == "Sure! Let me tell you a joke."


def test_unknown_response():
    generator = ResponseGenerator()
    assert generator.generate_response("weather") == "Sorry, I didn't understand that."
