# Nova AI — Portfolio Demo Script

Target length: 2–3 minutes.

## Before recording

1. Start the app with `streamlit run app.py`.
2. Confirm the Groq API key is configured locally.
3. Use a clean, non-sensitive demonstration conversation.
4. Do not show the terminal environment variables, API key, local database contents, or private conversations.
5. Confirm the memory page contains only facts you are comfortable showing.

## Recording sequence

### 1. Introduce the application (15–20 seconds)
Show the Nova AI chat page.

Suggested narration:
"Nova AI is a Python chatbot built with Streamlit, Groq, and SQLite. It supports persistent conversations, bounded context, summarization, and reusable user memory."

### 2. Demonstrate a conversation (20–30 seconds)
Send a normal question and show the generated response.

Suggested narration:
"The chat engine validates the message, persists it, assembles the conversation context, and calls the Groq-backed LLM service."

### 3. Demonstrate persistent memory extraction (30–40 seconds)
In a fresh exchange, state a durable non-sensitive fact that you are comfortable sharing, such as a project goal. Wait for the assistant response.

Suggested narration:
"After a completed exchange, a separate extraction service asks the model for structured facts. Pydantic validates the output, and the application stores sufficiently high-confidence facts in SQLite."

### 4. Show Manage Memories (25–35 seconds)
Open Manage Memories. Show category counts, the saved fact, and the edit/delete controls.

Suggested narration:
"Memory is separate from conversation history. I can review, filter, edit, or delete saved facts. The current retrieval strategy is keyword-based."

### 5. Demonstrate cross-conversation reuse (20–30 seconds)
Start a new conversation and ask a question that shares meaningful keywords with the saved fact. Show that the response can use the saved context.

Suggested narration:
"Because the memory is stored independently, a new conversation can retrieve relevant facts from an earlier conversation."

### 6. Close with engineering evidence (15–20 seconds)
Show the GitHub README and test summary.

Suggested narration:
"The project uses repository classes to isolate SQLite access and pytest to verify the main workflows. The latest recorded full test run completed with 120 passing tests."

## Suggested screenshots

Save actual screenshots (without secrets or personal conversation content) under `assets/`:

- `assets/chat-home.png`: clean chat landing page.
- `assets/chat-response.png`: example assistant response.
- `assets/manage-memories.png`: memory dashboard with sample facts.
- `assets/memory-edit.png`: edit form or saved change.
- `assets/github-tests.png`: terminal showing the successful test summary.

Only add screenshots that you have actually captured and reviewed. Do not fabricate test output or include private data.
