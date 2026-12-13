
from chatbot.intent_detector import IntentDetector


def test_greeting_intent():
    detector = IntentDetector()
    assert detector.detect_intent("Hello") == "greeting"


def test_information_intent():
    detector = IntentDetector()
    assert detector.detect_intent("Explain Python") == "information"


def test_gratitude_intent():
    detector = IntentDetector()
    assert detector.detect_intent("Thank you") == "gratitude"


def test_goodbye_intent():
    detector = IntentDetector()
    assert detector.detect_intent("Goodbye") == "goodbye"


def test_entertainment_intent():
    detector = IntentDetector()
    assert detector.detect_intent("Tell me a joke") == "entertainment"


def test_unknown_intent():
    detector = IntentDetector()
    assert detector.detect_intent("I like blue cars") == "unknown"
