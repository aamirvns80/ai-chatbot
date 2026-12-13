class ConversationMemory:
    def __init__(self):
        self.messages = []
        
    def add_message(self,role,content):
        message ={
            "role":role,
            "content":content
        }
        
        self.messages.append(message)
        
    def get_history(self):
        return self.messages
    
    def clear_history(self):
        self.messages.clear()