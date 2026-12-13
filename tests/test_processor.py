import pytest

from chatbot.processor import InputProcessor


def test_clean_text():
    processor = InputProcessor()

    result = processor.clean_text("    HELLO WORLD    ")

    assert result == "hello world"


def test_validate_input():
    processor = InputProcessor()

    assert processor.validate_input("Hello") is True
    assert processor.validate_input("") is False
    assert processor.validate_input("   ") is False
    assert processor.validate_input(123) is False
    
    
def text_clean_text_rejects_invalid_input():
    processor = InputProcessor()
    
    with pytest.raises(ValueError):
        processor.clean_text("")
        
def test_remove_stopwords():
    processor =InputProcessor()
    
    result = processor.remove_stopwords("I am learing Python and programming is interesting.")
    
    assert result ==[
        "learing",
        "python",
        "programming",
        "interesting",
        
    ]
    
    
def test_remove_punctuation():
    processor = InputProcessor()
    
    result = processor.remove_stopwords("Python is interesting!")
    
    assert result ==["python","interesting"]
        
def test_lemmatize_words():
    processor = InputProcessor()
    
    result = processor.lemmatize_words([
        "studies","cars","playing"
    ])
    
    assert result ==["study","car","playing"]