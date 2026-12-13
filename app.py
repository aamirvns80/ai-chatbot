
import streamlit as st

from chatbot.conversation_repository import ConversationRepository
from chatbot.engine import ChatEngine


# ==========================================
# 1. PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="AI Chatbot",
    page_icon="🤖",
    layout="centered"
)


# ==========================================
# 2. APPLICATION HEADER
# ==========================================

st.title("🤖 AI Chatbot")
st.caption("Powered by Python, Groq and Streamlit")


# ==========================================
# 3. INITIALIZE REPOSITORY
# ==========================================

repository = ConversationRepository()


# ==========================================
# 4. INITIALIZE SESSION STATE
# ==========================================

if "conversation_id" not in st.session_state:
    st.session_state.conversation_id = None

if "chat_engine" not in st.session_state:
    st.session_state.chat_engine = None

if "messages" not in st.session_state:
    st.session_state.messages = None

if "chat_error" not in st.session_state:
    st.session_state.chat_error = None


# ==========================================
# 5. SIDEBAR - CONVERSATION MANAGEMENT
# ==========================================

with st.sidebar:

    st.title("💬 Chat History")

    # Create a new conversation.
    if st.button(
        "➕ New Chat",
        use_container_width=True
    ):

        st.session_state.conversation_id = None
        st.session_state.chat_engine = None
        st.session_state.messages = None
        st.session_state.chat_error = None

        st.rerun()

    st.divider()

    st.subheader("Previous Conversations")

    # Retrieve conversations from SQLite.
    conversations = repository.get_all_conversations()

    if conversations:

        for conversation in conversations:

            conversation_id = conversation["id"]

            # Highlight active conversation.
            if conversation_id == st.session_state.conversation_id:
                button_label = f"🟢 Conversation {conversation_id}"
            else:
                button_label = f"Conversation {conversation_id}"

            if st.button(
                button_label,
                key=f"conversation_{conversation_id}",
                use_container_width=True
            ):

                st.session_state.conversation_id = conversation_id
                st.session_state.chat_engine = None
                st.session_state.messages = None
                st.session_state.chat_error = None

                st.rerun()

    else:
        st.caption("No previous conversations found.")


# ==========================================
# 6. INITIALIZE CHAT ENGINE
# ==========================================

if st.session_state.chat_engine is None:

    st.session_state.chat_engine = ChatEngine(
        conversation_id=st.session_state.conversation_id
    )

    # Store generated or selected conversation ID.
    st.session_state.conversation_id = (
        st.session_state.chat_engine.conversation_id
    )


# ==========================================
# 7. LOAD CONVERSATION HISTORY
# ==========================================

if st.session_state.messages is None:

    st.session_state.messages = repository.get_messages(
        st.session_state.conversation_id
    )


# ==========================================
# 8. DISPLAY ACTIVE CONVERSATION ID
# ==========================================

st.sidebar.divider()

st.sidebar.caption(
    f"Current Conversation ID: {st.session_state.conversation_id}"
)


# ==========================================
# 9. DISPLAY CHAT HISTORY
# ==========================================

for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])


# ==========================================
# 10. CHECK FOR PENDING MESSAGE
# ==========================================

pending_message = repository.get_pending_user_message(
    st.session_state.conversation_id
)


# ==========================================
# 11. DISPLAY ERROR MESSAGE
# ==========================================

if st.session_state.chat_error:

    st.error(st.session_state.chat_error)

    st.session_state.chat_error = None


# ==========================================
# 12. RETRY PENDING MESSAGE
# ==========================================

if pending_message is not None:

    st.warning(
        "Your previous message is awaiting an AI response. "
        "Please retry it before sending a new message."
    )

    st.info(
        f"Pending message: {pending_message['content']}"
    )

    if st.button(
        "🔄 Retry Previous Message",
        use_container_width=True
    ):

        with st.spinner("Retrying your previous message..."):

            try:

                assistant_response = (
                    st.session_state.chat_engine.retry_pending_message()
                )

                # Refresh conversation history.
                st.session_state.messages = (
                    repository.get_messages(
                        st.session_state.conversation_id
                    )
                )

                st.rerun()

            except Exception as error:

                st.session_state.chat_error = (
                    "Retry failed. Your message is still pending. "
                    "Please try again."
                )

                print(f"Chatbot retry error: {error}")

                st.rerun()


# ==========================================
# 13. CHAT INPUT AND AI RESPONSE
# ==========================================

user_input = st.chat_input(
    "Ask me anything...",
    disabled=pending_message is not None
)


if user_input:

    try:

        # Process the user message.
        assistant_response = (
            st.session_state.chat_engine.process_message(
                user_input
            )
        )

        # Refresh conversation history from SQLite.
        st.session_state.messages = (
            repository.get_messages(
                st.session_state.conversation_id
            )
        )

        st.rerun()

    except Exception as error:

        # Refresh history because the user message
        # may already have been saved in SQLite.
        st.session_state.messages = (
            repository.get_messages(
                st.session_state.conversation_id
            )
        )

        st.session_state.chat_error = (
            "Sorry, the AI service could not generate a response. "
            "Your message has been saved. Use Retry to try again."
        )

        # Print actual error for debugging.
        print(f"Chatbot error: {error}")

        st.rerun()
