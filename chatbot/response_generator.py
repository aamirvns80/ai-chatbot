
class ResponseGenerator:
    def generate_response(self,intent: str)->str:
        if intent == "greeting":
            return "Hello! How can I help you?"
        elif intent == "information":
            return "Sure! What would you like to know?"
        elif intent=="gratitude":
            return "You're welcome!"
        elif intent=="goodbye":
            return "Goodbye! Have a great day!"
        elif intent=="entertainment":
            return "Sure! Let me tell you a joke."
        else:
            return "Sorry, I didn't understand that."
        
        