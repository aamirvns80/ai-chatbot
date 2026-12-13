
import os

from dotenv import load_dotenv
from groq import Groq

load_dotenv()


class LLMService:

    def __init__(self):
        api_key = os.getenv("GROQ_API_KEY")

        if not api_key:
            raise ValueError("GROQ_API_KEY is not configured")

        self.client = Groq(api_key=api_key)

    def generate_response(
        self,
        messages: list[dict],
        summary: str = ""
    ) -> str:

        system_prompt = {
            "role": "system",
            "content": (
                "You are a helpful, professional AI assistant. "
                "Provide accurate, clear, and well-structured answers. "
                "Explain technical concepts in simple language. "
                "Use examples when helpful. "
                "If you do not know something, say so honestly."
            )
        }

        # Keep only the latest 10 conversation messages.
        recent_messages = messages[-10:]

        # Start with the main system instructions.
        conversation_messages = [system_prompt]

        # Include the previous conversation summary if available.
        if summary:
            conversation_messages.append({
                "role": "system",
                "content": (
                    f"Previous conversation summary: {summary}"
                )
            })

        # Add recent conversation messages.
        conversation_messages.extend(recent_messages)

        completion = self.client.chat.completions.create(
            model="openai/gpt-oss-120b",
            messages=conversation_messages,
            temperature=0.7,
            max_tokens=500
        )

        return completion.choices[0].message.content

    def generate_summary(
        self,
        messages: list[dict],
        existing_summary: str = ""
    ) -> str:

        summary_prompt = {
            "role": "system",
            "content": (
                "You are a conversation summarization assistant. "
                "Create a concise summary of the conversation. "
                "Preserve important user details, preferences, goals, "
                "decisions, and ongoing tasks. "
                "Combine the existing summary with the new conversation "
                "information. Do not invent information."
            )
        }

        summary_request = {
            "role": "user",
            "content": (
                f"Existing summary:\n{existing_summary}\n\n"
                f"New conversation messages:\n{messages}\n\n"
                "Create an updated summary."
            )
        }

        completion = self.client.chat.completions.create(
            model="openai/gpt-oss-120b",
            messages=[summary_prompt, summary_request],
            temperature=0.3,
            max_tokens=300
        )

        return completion.choices[0].message.content
