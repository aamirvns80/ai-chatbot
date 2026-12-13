import streamlit as st

from chatbot.memory_repository import MemoryRepository


st.set_page_config(
    page_title="Nova AI | Manage Memories",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    .stApp {
        background:
            radial-gradient(ellipse at 12% 0%, rgba(90, 111, 210, .16), transparent 34%),
            radial-gradient(ellipse at 90% 10%, rgba(62, 191, 173, .09), transparent 28%),
            #0b1020;
    }
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #111a2c 0%, #0d1424 100%);
    }
    .memory-intro {
        color: #aab5ca;
        font-size: 1rem;
        line-height: 1.65;
        max-width: 720px;
    }
    .memory-card {
        border: 1px solid rgba(148, 163, 184, .16);
        border-radius: 14px;
        padding: 1rem 1.1rem;
        background: rgba(17, 27, 46, .72);
        margin: .5rem 0;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

repository = MemoryRepository()
CATEGORIES = ["profile", "goal", "preference", "project", "skill"]

with st.sidebar:
    st.markdown("## ✦ Nova AI")
    st.caption("Your conversational workspace")
    st.page_link("app.py", label="Back to chat", icon=":material/chat:")

st.markdown("### NOVA AI · PERSONALIZATION")
st.title("Manage memories")
st.markdown(
    '<p class="memory-intro">'
    "Review the facts Nova AI has saved from your conversations. "
    "You can edit or delete any memory at any time. Changes affect future "
    "responses, not messages already sent."
    "</p>",
    unsafe_allow_html=True,
)

try:
    all_memories = repository.get_all_memories()
except Exception as error:
    st.error("Saved memories could not be loaded. Please try again.")
    st.exception(error)
    st.stop()

category_counts = {
    category: sum(memory["category"] == category for memory in all_memories)
    for category in CATEGORIES
}

metric_columns = st.columns(5)
for column, category in zip(metric_columns, CATEGORIES):
    column.metric(category.title(), category_counts[category])

st.divider()

filter_col, count_col = st.columns([2, 1], vertical_alignment="bottom")
with filter_col:
    selected_category = st.selectbox(
        "Filter by category",
        ["All categories", *CATEGORIES],
        key="memory_category_filter",
    )
with count_col:
    visible_count = (
        len(all_memories)
        if selected_category == "All categories"
        else category_counts[selected_category]
    )
    st.caption(f"{visible_count} memory record(s)")

visible_memories = [
    memory
    for memory in all_memories
    if selected_category == "All categories"
    or memory["category"] == selected_category
]

if not visible_memories:
    if all_memories:
        st.info("No saved memories in this category.")
    else:
        st.info(
            "Nova AI has not saved any memories yet. "
            "As you chat, it may save useful facts that you explicitly share."
        )
else:
    for memory in visible_memories:
        memory_key = memory["memory_key"]
        heading = memory_key.replace("_", " ").title()
        with st.expander(f"{heading} · {memory['category'].title()}", expanded=False):
            st.markdown(
                f'<div class="memory-card">{memory["memory_value"]}</div>',
                unsafe_allow_html=False,
            )
            detail_col1, detail_col2 = st.columns(2)
            detail_col1.caption(
                f"Confidence: {memory['confidence']:.0%}"
            )
            detail_col2.caption(
                f"Last updated: {memory['updated_at']}"
            )

            edit_tab, delete_tab = st.tabs(["Edit memory", "Delete memory"])
            with edit_tab:
                with st.form(f"edit_memory_{memory_key}"):
                    updated_value = st.text_area(
                        "Memory value",
                        value=memory["memory_value"],
                        max_chars=1000,
                        key=f"memory_value_{memory_key}",
                    )
                    updated_confidence = st.slider(
                        "Confidence",
                        min_value=0.0,
                        max_value=1.0,
                        value=float(memory["confidence"]),
                        step=0.05,
                        key=f"memory_confidence_{memory_key}",
                    )
                    save_changes = st.form_submit_button(
                        "Save changes",
                        type="primary",
                    )

                if save_changes:
                    try:
                        repository.update_memory(
                            memory_key,
                            updated_value,
                            confidence=updated_confidence,
                        )
                        st.success("Memory updated.")
                        st.rerun()
                    except ValueError as error:
                        st.error(str(error))
                    except Exception as error:
                        st.error("The memory could not be updated.")
                        st.exception(error)

            with delete_tab:
                st.warning(
                    "Deleting a memory is permanent. It will no longer be "
                    "available as context in future conversations."
                )
                confirmed = st.checkbox(
                    "I understand this memory will be permanently deleted.",
                    key=f"confirm_delete_memory_{memory_key}",
                )
                if st.button(
                    "Delete this memory",
                    key=f"delete_memory_{memory_key}",
                    type="primary",
                    disabled=not confirmed,
                ):
                    try:
                        repository.delete_memory(memory_key)
                        st.success("Memory deleted.")
                        st.rerun()
                    except ValueError as error:
                        st.error(str(error))
                    except Exception as error:
                        st.error("The memory could not be deleted.")
                        st.exception(error)

st.divider()
st.caption(
    "Privacy note: Nova AI's memory store is separate from conversation history. "
    "Deleting a conversation does not automatically delete its saved memories."
)
