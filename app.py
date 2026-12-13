import base64

import streamlit as st
import streamlit.components.v1 as components

from chatbot.conversation_repository import ConversationRepository
from chatbot.engine import ChatEngine


# --------------------------------------------------
# Page configuration
# --------------------------------------------------

st.set_page_config(
    page_title="Nova AI | Assistant",
    page_icon="✨",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --------------------------------------------------
# Visual theme
# --------------------------------------------------

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Space+Grotesk:wght@500;600;700&display=swap');

    :root {
        --ink: #e9edf7;
        --muted: #9aa6bd;
        --panel: #111827;
        --panel-2: #172236;
        --line: rgba(148, 163, 184, .16);
        --accent: #8b9cff;
        --accent-2: #62d6c5;
    }

    html, body, [class*="css"] {
        font-family: 'DM Sans', sans-serif;
    }

    .stApp {
        background:
            radial-gradient(ellipse at 12% 0%, rgba(90, 111, 210, .16), transparent 34%),
            radial-gradient(ellipse at 90% 10%, rgba(62, 191, 173, .09), transparent 28%),
            #0b1020;
        color: var(--ink);
    }

    [data-testid="stHeader"] { background: rgba(11, 16, 32, .72); }

    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #111a2c 0%, #0d1424 100%);
        border-right: 1px solid var(--line);
    }

    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
        color: var(--muted);
    }

    .block-container {
        max-width: 1050px;
        padding-top: 2rem;
        padding-bottom: 7rem;
    }

    h1, h2, h3 {
        font-family: 'Space Grotesk', sans-serif !important;
        letter-spacing: -.035em;
        color: var(--ink);
    }

    .brand-kicker {
        color: var(--accent-2);
        font-size: .72rem;
        font-weight: 700;
        letter-spacing: .18em;
        text-transform: uppercase;
        margin-bottom: .35rem;
    }

    .hero-title {
        font-family: 'Space Grotesk', sans-serif;
        font-size: clamp(2rem, 4vw, 3.25rem);
        font-weight: 700;
        line-height: 1.08;
        letter-spacing: -.055em;
        color: #f3f6ff;
        margin: 0;
    }

    .hero-copy {
        color: #aab5ca;
        font-size: 1rem;
        line-height: 1.65;
        max-width: 650px;
        margin-top: .8rem;
    }

    .topbar {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 1rem;
        padding: .85rem 1.1rem;
        border: 1px solid var(--line);
        border-radius: 16px;
        background: rgba(17, 27, 46, .72);
        margin-bottom: 2.2rem;
    }

    .brand-lockup {
        display: flex;
        align-items: center;
        gap: .7rem;
        font-family: 'Space Grotesk', sans-serif;
        font-size: 1.05rem;
        font-weight: 700;
        color: #f3f6ff;
    }

    .brand-mark {
        display: grid;
        place-items: center;
        width: 36px;
        height: 36px;
        border-radius: 11px;
        background: linear-gradient(135deg, #7c8fff, #54cdbc);
        color: #0b1020;
        font-size: 1.1rem;
    }

    .online-pill {
        color: #8ce5d5;
        border: 1px solid rgba(98, 214, 197, .25);
        background: rgba(98, 214, 197, .08);
        border-radius: 999px;
        padding: .35rem .7rem;
        font-size: .75rem;
        font-weight: 600;
        white-space: nowrap;
    }

    .welcome-card {
        border: 1px solid var(--line);
        border-radius: 22px;
        padding: 1.5rem;
        background: linear-gradient(145deg, rgba(26, 39, 64, .92), rgba(15, 24, 42, .92));
        box-shadow: 0 18px 55px rgba(0, 0, 0, .18);
        margin: 1.6rem 0 1.2rem;
    }

    .welcome-eyebrow {
        color: var(--accent-2);
        font-size: .75rem;
        font-weight: 700;
        letter-spacing: .14em;
        text-transform: uppercase;
    }

    .welcome-heading {
        font-family: 'Space Grotesk', sans-serif;
        color: #f3f6ff;
        font-size: 1.8rem;
        font-weight: 700;
        letter-spacing: -.04em;
        margin: .45rem 0;
    }

    .welcome-text {
        color: #aab5ca;
        line-height: 1.6;
        margin-bottom: 0;
    }

    .suggestion {
        height: 100%;
        min-height: 105px;
        padding: 1rem;
        border: 1px solid var(--line);
        border-radius: 15px;
        background: rgba(20, 31, 51, .8);
    }

    .suggestion-title {
        color: #e7ecf8;
        font-weight: 600;
        margin-bottom: .35rem;
    }

    .suggestion-copy {
        color: #98a6bf;
        font-size: .86rem;
        line-height: 1.45;
    }

    [data-testid="stChatMessage"] {
        border: 1px solid var(--line);
        border-radius: 16px;
        background: rgba(18, 28, 47, .66);
        padding: .8rem 1rem;
        margin: .45rem 0 .8rem;
    }

    [data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] {
        line-height: 1.65;
    }

    .chat-heading {
        font-family: 'Space Grotesk', sans-serif;
        color: #f3f6ff;
        font-size: 1.45rem;
        font-weight: 700;
        letter-spacing: -.035em;
        margin: .25rem 0 .15rem;
    }

    .chat-subheading {
        color: #98a6bf;
        font-size: .85rem;
        margin-bottom: 1.1rem;
    }

    [data-testid="stChatInput"] {
        border: 1px solid rgba(139, 156, 255, .35);
        border-radius: 18px;
        background: #121d31;
        box-shadow: 0 10px 35px rgba(0, 0, 0, .22);
    }

    [data-testid="stChatInput"] textarea { color: #f3f6ff !important; }

    .stButton > button {
        border-radius: 12px;
        border: 1px solid var(--line);
        transition: all .18s ease;
    }

    .stButton > button[kind="primary"] {
        background: linear-gradient(110deg, #7e91ff, #5acdbd);
        color: #0b1020;
        border: 0;
        font-weight: 700;
    }

    .stButton > button:hover {
        border-color: rgba(139, 156, 255, .6);
        transform: translateY(-1px);
    }

    [data-testid="stSidebar"] .stButton > button {
        text-align: left;
        background: rgba(255, 255, 255, .035);
        color: #dce4f5;
    }

    .sidebar-label {
        color: #7f8da8;
        font-size: .7rem;
        font-weight: 700;
        letter-spacing: .14em;
        text-transform: uppercase;
        margin: 1.2rem 0 .55rem;
    }

    .sidebar-footer {
        color: #75839c;
        font-size: .75rem;
        border-top: 1px solid var(--line);
        padding-top: 1rem;
        margin-top: 1.5rem;
    }

    .stAlert { border-radius: 14px; }

    @media (max-width: 700px) {
        .block-container { padding: 1rem 1rem 6rem; }
        .topbar { margin-bottom: 1.4rem; }
        .hero-copy { font-size: .93rem; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# --------------------------------------------------
# Initialize repository and session state
# --------------------------------------------------

MAX_VISIBLE_CONVERSATIONS = 10

repository = ConversationRepository()

if "conversation_id" not in st.session_state:
    st.session_state.conversation_id = None
if "chat_engine" not in st.session_state:
    st.session_state.chat_engine = None
if "messages" not in st.session_state:
    st.session_state.messages = None
if "chat_error" not in st.session_state:
    st.session_state.chat_error = None
if "conversation_search" not in st.session_state:
    st.session_state.conversation_search = ""
if "conversation_page" not in st.session_state:
    st.session_state.conversation_page = 0


def reset_conversation_search():
    """Clear search and return to the first page before widgets are created."""
    st.session_state.conversation_search = ""
    st.session_state.conversation_page = 0


def reset_conversation_page():
    """Return to the first page whenever the search query changes."""
    st.session_state.conversation_page = 0


# --------------------------------------------------
# Sidebar: conversation navigation
# --------------------------------------------------

with st.sidebar:
    st.markdown(
        """
        <div style="padding:.4rem 0 1rem">
            <div class="brand-lockup">
                <span class="brand-mark">✦</span>
                <span>Nova AI</span>
            </div>
            <div style="color:#8190aa;font-size:.78rem;margin:.55rem 0 0 2.9rem">
                Your conversational workspace
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.page_link(
        "pages/2_Manage_Memories.py",
        label="Manage memories",
        icon=":material/psychology:",
        use_container_width=True,
    )

    if st.button("＋  Start a new chat", type="primary", use_container_width=True):
        st.session_state.conversation_id = None
        st.session_state.chat_engine = None
        st.session_state.messages = None
        st.session_state.chat_error = None
        st.rerun()

    st.markdown('<div class="sidebar-label">Find a conversation</div>', unsafe_allow_html=True)

    search_term = st.text_input(
        "Search by chat ID or message text",
        key="conversation_search",
        placeholder="Search conversations...",
        label_visibility="collapsed",
        on_change=reset_conversation_page,
    )

    PAGE_SIZE = 10
    conversations, total_matches = repository.search_conversations(
        search_term=search_term,
        limit=PAGE_SIZE,
        offset=st.session_state.conversation_page * PAGE_SIZE,
    )
    total_pages = max(1, (total_matches + PAGE_SIZE - 1) // PAGE_SIZE)

    st.caption(
        f"{total_matches} matching conversation(s) · "
        f"Page {st.session_state.conversation_page + 1} of {total_pages}"
    )

    if conversations:
        for conversation in conversations:
            conversation_id = conversation["id"]
            is_active = conversation_id == st.session_state.conversation_id
            title = conversation.get("title") or f"Chat {conversation_id}"
            label = (
                f"●  {title}"
                if is_active
                else f"◦  {title}"
            )

            if st.button(
                label,
                key=f"conversation_{conversation_id}",
                use_container_width=True,
            ):
                st.session_state.conversation_id = conversation_id
                st.session_state.chat_engine = None
                st.session_state.messages = None
                st.session_state.chat_error = None
                st.rerun()
    else:
        st.caption("No conversations match your search.")

    if total_pages > 1:
        previous_col, page_col, next_col = st.columns([1, 1, 1])
        with previous_col:
            if st.button(
                "←",
                key="previous_conversation_page",
                disabled=st.session_state.conversation_page == 0,
                use_container_width=True,
            ):
                st.session_state.conversation_page -= 1
                st.rerun()
        with page_col:
            st.caption(
                f"{st.session_state.conversation_page + 1}/{total_pages}"
            )
        with next_col:
            if st.button(
                "→",
                key="next_conversation_page",
                disabled=st.session_state.conversation_page >= total_pages - 1,
                use_container_width=True,
            ):
                st.session_state.conversation_page += 1
                st.rerun()

    if st.session_state.conversation_id is not None:
        st.markdown('<div class="sidebar-label">Manage current chat</div>', unsafe_allow_html=True)
        with st.expander("Rename conversation"):
            current_title = repository.get_conversation(
                st.session_state.conversation_id
            )["title"]
            with st.form("rename_conversation_form"):
                new_title = st.text_input(
                    "Conversation title",
                    value=current_title,
                    max_chars=80,
                )
                rename_submitted = st.form_submit_button("Save title")
            if rename_submitted:
                try:
                    repository.rename_conversation(
                        st.session_state.conversation_id, new_title
                    )
                    st.success("Conversation renamed.")
                    st.rerun()
                except ValueError as error:
                    st.error(str(error))

        with st.expander("Export conversation"):
            export_messages = repository.get_messages(
                st.session_state.conversation_id
            )
            export_title = repository.get_conversation(
                st.session_state.conversation_id
            )["title"] or f"Chat {st.session_state.conversation_id}"
            markdown_export = f"# {export_title}\\n\\n"
            for item in export_messages:
                speaker = "You" if item["role"] == "user" else "Nova AI"
                markdown_export += f"## {speaker}\\n\\n{item['content']}\\n\\n"
            st.download_button(
                "Download as Markdown",
                data=markdown_export,
                file_name=f"nova-chat-{st.session_state.conversation_id}.md",
                mime="text/markdown",
                use_container_width=True,
            )
            plain_export = "\\n\\n".join(
                f"{'You' if item['role'] == 'user' else 'Nova AI'}: {item['content']}"
                for item in export_messages
            )
            st.download_button(
                "Download as TXT",
                data=plain_export,
                file_name=f"nova-chat-{st.session_state.conversation_id}.txt",
                mime="text/plain",
                use_container_width=True,
            )

        with st.expander("Delete conversation"):
            st.warning("This permanently deletes the conversation and all its messages.")
            confirm_delete = st.checkbox(
                "I understand this cannot be undone",
                key=f"confirm_delete_{st.session_state.conversation_id}",
            )
            if st.button(
                "Delete this conversation",
                type="primary",
                disabled=not confirm_delete,
                key=f"delete_conversation_{st.session_state.conversation_id}",
            ):
                deleted_id = st.session_state.conversation_id
                repository.delete_conversation(deleted_id)
                st.session_state.conversation_id = None
                st.session_state.chat_engine = None
                st.session_state.messages = None
                st.session_state.chat_error = None
                st.success(f"Conversation {deleted_id} deleted.")
                st.rerun()

    st.button(
        "Back to latest chats",
        use_container_width=True,
        on_click=reset_conversation_search,
    )

    st.markdown(
        """
        <div class="sidebar-footer">
            <div style="font-weight:600;color:#aab5ca;margin-bottom:.3rem">AI workspace</div>
            Powered by Groq · Python · SQLite
        </div>
        """,
        unsafe_allow_html=True,
    )


# --------------------------------------------------
# Initialize chat engine and load messages
# --------------------------------------------------

if st.session_state.chat_engine is None:
    st.session_state.chat_engine = ChatEngine(
        conversation_id=st.session_state.conversation_id
    )
    st.session_state.conversation_id = (
        st.session_state.chat_engine.conversation_id
    )

if st.session_state.messages is None:
    st.session_state.messages = repository.get_messages(
        st.session_state.conversation_id
    )


# --------------------------------------------------
# Main workspace header
# --------------------------------------------------

header_col, action_col = st.columns([5, 1.35], vertical_alignment="center")

with header_col:
    st.markdown(
        """
        <div class="brand-lockup">
            <span class="brand-mark">✦</span>
            <span>Nova AI <span style="color:#8b9cff">/</span> Assistant</span>
        </div>
        """,
        unsafe_allow_html=True,
    )

with action_col:
    if st.button("＋ New chat", key="main_new_chat", use_container_width=True):
        st.session_state.conversation_id = None
        st.session_state.chat_engine = None
        st.session_state.messages = None
        st.session_state.chat_error = None
        st.rerun()

if st.session_state.messages:
    current_conversation = repository.get_conversation(
        st.session_state.conversation_id
    )
    conversation_title = (
        current_conversation["title"]
        or f"Conversation #{st.session_state.conversation_id}"
    )
    safe_title = (
        conversation_title.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
        .replace("'", "&#x27;")
    )
    st.markdown(
        f'<div class="chat-heading">{safe_title}</div>'
        '<div class="chat-subheading">Your saved conversation</div>',
        unsafe_allow_html=True,
    )
else:
    st.markdown(
        """
        <div class="brand-kicker">A smarter way to think</div>
        <h1 class="hero-title">What can I help you<br>explore today?</h1>
        <p class="hero-copy">
            Ask questions, work through ideas, or explore something new.
            Your conversations are saved so you can pick up where you left off.
        </p>
        """,
        unsafe_allow_html=True,
    )


# --------------------------------------------------
# Display conversation history or welcome state
# --------------------------------------------------

if not st.session_state.messages:
    st.markdown(
        """
        <div class="welcome-card">
            <div class="welcome-eyebrow">Welcome to Nova AI</div>
            <div class="welcome-heading">A clear answer starts with a good question.</div>
            <p class="welcome-text">
                Your AI assistant is ready. Type a message below to begin.
                Previous conversations remain available in the sidebar.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    col1, col2 = st.columns(2)
    with col1:
        st.markdown(
            """
            <div class="suggestion">
                <div class="suggestion-title">✧ Learn something</div>
                <div class="suggestion-copy">Break down a difficult concept into simple, practical steps.</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with col2:
        st.markdown(
            """
            <div class="suggestion">
                <div class="suggestion-title">⌘ Build an idea</div>
                <div class="suggestion-copy">Plan a project, explore solutions, or improve your code.</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
else:
    for message_index, message in enumerate(st.session_state.messages):
        avatar = "👤" if message["role"] == "user" else "🤖"
        with st.chat_message(message["role"], avatar=avatar):
            st.markdown(message["content"])

            if message["role"] == "assistant":
                encoded_content = base64.b64encode(
                    message["content"].encode("utf-8")
                ).decode("ascii")
                component_html = f"""
                    <div style="display:flex;justify-content:flex-end;
                                font-family:Arial,sans-serif;">
                      <button id="copy-{message_index}" style="
                        border:1px solid #34415b;border-radius:8px;
                        background:#172236;color:#cbd5e1;padding:5px 11px;
                        cursor:pointer;font-size:12px;">
                        Copy response
                      </button>
                      <span id="status-{message_index}" style="
                        color:#62d6c5;font-size:12px;margin:7px 0 0 8px;"></span>
                    </div>
                    <script>
                      const encoded = "{encoded_content}";
                      const decoded = Uint8Array.from(
                        atob(encoded), char => char.charCodeAt(0)
                      );
                      const responseText = new TextDecoder().decode(decoded);
                      document.getElementById("copy-{message_index}")
                        .addEventListener("click", async () => {{
                          const status = document.getElementById("status-{message_index}");
                          try {{
                            await navigator.clipboard.writeText(responseText);
                            status.textContent = "Copied";
                          }} catch (error) {{
                            const field = document.createElement("textarea");
                            field.value = responseText;
                            document.body.appendChild(field);
                            field.select();
                            document.execCommand("copy");
                            field.remove();
                            status.textContent = "Copied";
                          }}
                        }});
                    </script>
                """
                components.html(component_html, height=38)

    # Scroll the chat viewport to the latest rendered message.
    components.html(
        """
        <script>
          const app = window.parent.document.querySelector(
            '[data-testid="stAppViewContainer"]'
          );
          if (app) {
            app.scrollTo({ top: app.scrollHeight, behavior: "smooth" });
          }
        </script>
        """,
        height=0,
    )


# --------------------------------------------------
# Pending message recovery
# --------------------------------------------------

pending_message = repository.get_pending_user_message(
    st.session_state.conversation_id
)

if st.session_state.chat_error:
    st.error(st.session_state.chat_error)
    st.session_state.chat_error = None

if pending_message is not None:
    st.warning(
        "Your previous message is saved, but the assistant has not replied yet."
    )
    with st.expander("View pending message", expanded=True):
        st.write(pending_message["content"])

    if st.button("↻  Retry previous message", type="primary", use_container_width=True):
        with st.spinner("Generating your response..."):
            try:
                st.session_state.chat_engine.retry_pending_message()
                st.session_state.conversation_id = (
                    st.session_state.chat_engine.conversation_id
                )
                st.session_state.messages = repository.get_messages(
                    st.session_state.conversation_id
                )
                st.rerun()
            except Exception as error:
                st.session_state.chat_error = (
                    "The retry could not be completed. Your message is still saved. "
                    "Please try again."
                )
                print(f"Chatbot retry error: {error}")
                st.rerun()


# --------------------------------------------------
# Chat input and response generation
# --------------------------------------------------

user_input = st.chat_input(
    "Message Nova AI...",
    disabled=pending_message is not None,
)

if user_input:
    try:
        with st.spinner("Nova is thinking..."):
            st.session_state.chat_engine.process_message(user_input)

        st.session_state.conversation_id = (
            st.session_state.chat_engine.conversation_id
        )
        st.session_state.messages = repository.get_messages(
            st.session_state.conversation_id
        )
        st.rerun()

    except Exception as error:
        st.session_state.conversation_id = (
            st.session_state.chat_engine.conversation_id
        )
        st.session_state.messages = repository.get_messages(
            st.session_state.conversation_id
        )
        st.session_state.chat_error = (
            "The AI service could not generate a response. "
            "Your message has been saved. Use Retry to try again."
        )
        print(f"Chatbot error: {error}")
        st.rerun()
