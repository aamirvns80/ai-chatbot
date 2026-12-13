import logging

from chatbot.conversation_repository import ConversationRepository
from chatbot.llm_service import LLMService
from chatbot.memory_extractor import MemoryExtractor
from chatbot.memory_repository import MemoryRepository
from chatbot.memory_retriever import MemoryRetriever
from chatbot.processor import InputProcessor


logger = logging.getLogger(__name__)


class ChatEngine:

    MAX_CONTEXT_EXCHANGES = 5
    MIN_MEMORY_CONFIDENCE = 0.80

    def __init__(self, conversation_id=None):
        self.processor = InputProcessor()
        self.llm_service = LLMService()
        self.repository = ConversationRepository()
        self.memory_retriever = MemoryRetriever()

        # Defer database creation until the first valid user message.
        self.conversation_id = conversation_id

    @staticmethod
    def _get_complete_exchange_messages(messages):
        complete_messages = []
        index = 0

        while index + 1 < len(messages):
            user_message = messages[index]
            assistant_message = messages[index + 1]

            if user_message["role"] != "user":
                break

            if assistant_message["role"] != "assistant":
                break

            complete_messages.extend([user_message, assistant_message])
            index += 2

        return complete_messages

    def _get_context_messages(self):
        unsummarized_messages = (
            self.repository.get_unsummarized_messages(self.conversation_id)
        )

        # Separate the current unanswered user message.
        pending_message = None
        if (
            unsummarized_messages
            and unsummarized_messages[-1]["role"] == "user"
        ):
            pending_message = unsummarized_messages.pop()

        complete_messages = self._get_complete_exchange_messages(
            unsummarized_messages
        )

        if pending_message is not None:
            max_messages = (self.MAX_CONTEXT_EXCHANGES - 1) * 2
        else:
            max_messages = self.MAX_CONTEXT_EXCHANGES * 2

        recent_messages = complete_messages[-max_messages:]

        if pending_message is not None:
            recent_messages.append(pending_message)

        return [
            {"role": message["role"], "content": message["content"]}
            for message in recent_messages
        ]

    def _add_memory_context(self, messages, query):
        """Prepend relevant saved memories; continue normally if retrieval fails."""
        try:
            memories = self.memory_retriever.retrieve(query)
        except Exception:
            logger.warning(
                "Memory retrieval failed; continuing without memory context.",
                exc_info=True,
            )
            return messages

        if not memories:
            return messages

        memory_lines = [
            (
                f"- [{memory['category']}] {memory['memory_key']}: "
                f"{memory['memory_value']}"
            )
            for memory in memories
        ]

        memory_context = {
            "role": "system",
            "content": (
                "Relevant saved user memories (use as context, not as guaranteed truth):\n"
                + "\n".join(memory_lines)
            ),
        }

        return [memory_context, *messages]


    def _extract_and_save_memories(
        self, user_message: str, assistant_response: str
    ) -> None:
        """Best-effort extraction from one completed exchange."""
        exchange = [
            {"role": "user", "content": user_message},
            {"role": "assistant", "content": assistant_response},
        ]

        try:
            extraction = MemoryExtractor().extract(exchange)
        except Exception:
            logger.warning(
                "Memory extraction failed; continuing without saving memories.",
                exc_info=True,
            )
            return

        eligible_memories = [
            memory
            for memory in extraction.memories
            if memory.confidence >= self.MIN_MEMORY_CONFIDENCE
        ]
        if not eligible_memories:
            return

        try:
            memory_repository = MemoryRepository()
        except Exception:
            logger.warning(
                "Memory repository initialization failed; memories were not saved.",
                exc_info=True,
            )
            return

        for memory in eligible_memories:
            try:
                memory_repository.save_memory(
                    memory_key=memory.memory_key,
                    memory_value=memory.memory_value,
                    category=memory.category,
                    source_conversation_id=self.conversation_id,
                    confidence=memory.confidence,
                )
            except Exception:
                logger.warning(
                    "Failed to save extracted memory '%s'.",
                    memory.memory_key,
                    exc_info=True,
                )

    def retry_pending_message(self) -> str:
        pending_message = self.repository.get_pending_user_message(
            self.conversation_id
        )

        if pending_message is None:
            raise ValueError("No pending message to retry")

        summary = self.repository.get_summary(self.conversation_id)
        messages = self._get_context_messages()
        messages = self._add_memory_context(
            messages,
            pending_message["content"],
        )

        response = self.llm_service.generate_response(
            messages,
            summary=summary,
        )

        self.repository.add_message(
            self.conversation_id,
            "assistant",
            response,
        )

        self._extract_and_save_memories(
            pending_message["content"],
            response,
        )

        return response

    def process_message(self, message: str) -> str:
        # Validate before creating a database record.
        cleaned_text = self.processor.clean_text(message)

        if self.conversation_id is None:
            self.conversation_id = self.repository.create_conversation()

        pending_message = self.repository.get_pending_user_message(
            self.conversation_id
        )

        if pending_message is not None:
            raise ValueError(
                "A previous message is awaiting a response. "
                "Please retry that message before sending a new one."
            )

        self.repository.add_message(
            self.conversation_id,
            "user",
            cleaned_text,
        )

        summary = self.repository.get_summary(self.conversation_id)
        messages = self._get_context_messages()
        messages = self._add_memory_context(messages, cleaned_text)

        response = self.llm_service.generate_response(
            messages,
            summary=summary,
        )

        self.repository.add_message(
            self.conversation_id,
            "assistant",
            response,
        )

        self._extract_and_save_memories(cleaned_text, response)

        unsummarized_messages = (
            self.repository.get_unsummarized_messages(self.conversation_id)
        )

        if len(unsummarized_messages) > 10:
            complete_messages = self._get_complete_exchange_messages(
                unsummarized_messages
            )

            if complete_messages:
                updated_summary = self.llm_service.generate_summary(
                    [
                        {"role": item["role"], "content": item["content"]}
                        for item in complete_messages
                    ],
                    existing_summary=summary,
                )

                last_message_id = complete_messages[-1]["id"]
                self.repository.update_summary_and_checkpoint(
                    self.conversation_id,
                    updated_summary,
                    last_message_id,
                )

        return response
