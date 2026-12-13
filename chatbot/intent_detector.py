from chatbot.processor import InputProcessor


class IntentDetector:
    def detect_intent(self,text: str)->str:
        text = InputProcessor().clean_text(text)
        
        if not text:
            return "unknown"
        words = text.split()
        
        if any(word in words for word in ["hello","hi","hey"]):
            return "greeting"
        
        elif any(word in words for word in ["what","explain","describe"]):
            return "information"
        elif "thanks" in words or "thank you" in text:
            return "gratitude"
        
        elif any(word in words for word in ["joke","funny"]):
            return "entertainment"
        elif any(phrase in text for phrase in ["bye","goodbye","see you"]):
            return "goodbye"
        
        return "unknown"
        
        