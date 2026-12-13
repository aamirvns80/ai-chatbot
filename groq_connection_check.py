from chatbot.llm_service import LLMService

llm = LLMService()

messages =[{
    "role": "user",
    "content": "Explain Python in two simple sentences."
}]

response = llm.generate_response(
    messages
)

print("Groq API response")
print(response)