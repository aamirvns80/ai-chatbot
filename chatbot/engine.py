
from chatbot.conversation_repository import ConversationRepository
from chatbot.llm_service import LLMService
from chatbot.processor import InputProcessor


class ChatEngine:
    
    MAX_CONTEXT_EXCHANGES = 5

    def __init__(self, conversation_id=None):
        self.processor = InputProcessor()
        self.llm_service = LLMService()
        self.repository = ConversationRepository()

        # Defer database creation until the first valid user message.
        self.conversation_id = conversation_id
            
    
    @staticmethod
    def _get_complete_exchange_messages(messages):
        complete_messages = []

        index = 0

        while index + 1 < len(messages):

            user_message = messages[index]
            assistant_message = messages[index + 1]

            # Validate the expected message order.
            if user_message["role"] != "user":
                break

            if assistant_message["role"] != "assistant":
                break

            # Include only complete user-assistant exchanges.
            complete_messages.extend([
                user_message,
                assistant_message
            ])

            index += 2

        return complete_messages
    
    
    
    
    def _get_context_messages(self):
        unsummarized_messages = (
            self.repository.get_unsummarized_messages(
                self.conversation_id
            )
        )

        # Separate the current unanswered user message.
        pending_message = None

        if (
            unsummarized_messages
            and unsummarized_messages[-1]["role"] == "user"
        ):
            pending_message = unsummarized_messages.pop()

        # Select only complete historical exchanges.
        complete_messages = self._get_complete_exchange_messages(
            unsummarized_messages
        )

        # Reserve one exchange slot for the current user message.
        if pending_message is not None:
            max_messages = (self.MAX_CONTEXT_EXCHANGES - 1) * 2
        else:
            max_messages = self.MAX_CONTEXT_EXCHANGES * 2

        recent_messages = complete_messages[-max_messages:]

        # Add the current user message back to the context.
        if pending_message is not None:
            recent_messages.append(pending_message)

        # Remove database-specific IDs.
        return [
            {
                "role": message["role"],
                "content": message["content"]
            }
            for message in recent_messages
        ]

    
    
    def retry_pending_message(self) -> str:
        # 1. Find the unanswered user message.
        pending_message = self.repository.get_pending_user_message(
            self.conversation_id
        )

        if pending_message is None:
            raise ValueError("No pending message to retry")

        # 2. Retrieve the existing summary.
        summary = self.repository.get_summary(
            self.conversation_id
        )

        # 3. Retrieve conversation history.
        messages = self._get_context_messages()

        # 4. Ask the LLM to generate the missing response.
        response = self.llm_service.generate_response(
            messages,
            summary=summary
        )

        # 5. Save the assistant response.
        self.repository.add_message(
            self.conversation_id,
            "assistant",
            response
        )

        return response



    def process_message(self, message: str) -> str:
        
        # Validate before creating a database record, so blank input never
        # creates an empty conversation.
        cleaned_text = self.processor.clean_text(message)

        if self.conversation_id is None:
            self.conversation_id = self.repository.create_conversation()

        # Check whether a previous user message is unanswered.
        pending_message = self.repository.get_pending_user_message(
            self.conversation_id
        )

        if pending_message is not None:
            raise ValueError(
            "A previous message is awaiting a response. "
            "Please retry that message before sending a new one."
        )


        # Save the validated user message.
        self.repository.add_message(
            self.conversation_id,
            "user",
            cleaned_text
        )

        # 2. Retrieve the existing conversation summary.
        summary = self.repository.get_summary(
            self.conversation_id
        )

        # 3. Retrieve conversation history.
        messages = self._get_context_messages()

        # 4. Generate the assistant response.
        response = self.llm_service.generate_response(
            messages,
            summary=summary
        )

        # 5. Save the assistant response.
        self.repository.add_message(
            self.conversation_id,
            "assistant",
            response
        )

        # 6. Retrieve messages not yet summarized.
        unsummarized_messages = (
            self.repository.get_unsummarized_messages(
                self.conversation_id
            )
        )

        # 7. Summarize when more than 10 messages accumulate.
        if len(unsummarized_messages) > 10:
            
            complete_messages = self._get_complete_exchange_messages(
                                unsummarized_messages
                                                    )

            # Select complete user-assistant pairs.
           

            if complete_messages:
                updated_summary = self.llm_service.generate_summary(
                    [
                        {
                            "role": item["role"],
                            "content": item["content"]
                        }
                        for item in complete_messages
                    ],
                    existing_summary=summary
                )

                last_message_id = complete_messages[-1]["id"]

                self.repository.update_summary_and_checkpoint(
                    self.conversation_id,
                    updated_summary,
                    last_message_id
                )

        return response
