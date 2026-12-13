import string

import nltk
from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer
from nltk.tokenize import wordpunct_tokenize


class InputProcessor:

    def clean_text(self,text:str)->str:
        if not self.validate_input(text):
            raise ValueError("Input must be a non-empt string")
        return text.strip().lower()



    def validate_input(self,text: str)-> bool:
        return bool(isinstance(text, str) and text.strip())
    
    
    def tokenize(self,text:str)->list[str]:
        if not self.validate_input(text):
            raise ValueError("Input must be a non-string")
        
        cleaned_text = self.clean_text(text)
        
        tokens = wordpunct_tokenize(cleaned_text)
        
        return tokens
    
    
    def remove_stopwords(self, text: str)-> list[str]:
        if not self.validate_input(text):
            raise ValueError("Input must be a non-empt string")
        
        cleaned_text = self.clean_text(text)
        tokens = wordpunct_tokenize(cleaned_text)
       
        
        stop_words = set(stopwords.words("english"))
        
        
        
        filtered_words = [
            word for word in tokens if word not in stop_words 
            and word not in string.punctuation
        ]
        
        return filtered_words
    
    def lemmatize_words(self,words:list[str])-> list[str]:
        lemmatizer = WordNetLemmatizer()
        
        lemmatized_words = [
            lemmatizer.lemmatize(word)
            for word in words
        ]
        
        return lemmatized_words
        
    