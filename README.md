# Nova AI — Persistent-Memory Chatbot

Nova AI is a Python chatbot application with a Streamlit interface, Groq-powered language-model responses, SQLite persistence, conversation summarization, and structured cross-conversation user memory.

It is built as a learning and portfolio project to demonstrate backend-oriented application design: service boundaries, repository classes, data validation, persistence, error handling, and automated tests.

**Repository:** [aamirvns80/ai-chatbot](https://github.com/aamirvns80/ai-chatbot)

## Features

### Chat and conversation management
- Browser-based chat interface built with Streamlit.
- LLM responses generated through the Groq API.
- Conversations and messages persisted in SQLite.
- Lazy conversation creation: an empty conversation is not stored until the first valid message.
- Automatic conversation title from the first user message.
- Search conversations by ID, title, or message text, with pagination.
- Rename, delete, and export conversations as Markdown or TXT.
- Retry a saved user message if response generation fails.

### Context management
- Recent conversation context is bounded to the latest five complete exchanges in the chat engine.
- The LLM service sends at most the latest ten conversation messages in a response request.
- Older exchanges can be summarized and stored with a message checkpoint.
- Summary and checkpoint are updated together.

### Persistent user memory
- Structured memory categories: `profile`, `goal`, `preference`, `project`, and `skill`.
- Groq-backed extraction from completed user/assistant exchanges.
- Pydantic validation of model-produced memory data.
- Only memories with confidence of at least 0.80 are saved by the chat engine.
- Extraction instructions require explicit user-supported facts; assistant statements are context, not evidence.
- Passwords, API keys, access tokens, financial account details, and other sensitive information are excluded by the extraction policy.
- SQLite-backed memory storage with create/update/read/delete operations.
- Keyword-overlap retrieval to add relevant saved facts to future chat context.
- Separate Streamlit page to review, filter, edit, and delete memories.
- Memories are independent of conversation history; deleting a source conversation sets its memory source reference to NULL rather than deleting the memory.

> Memory retrieval in this version is keyword-based, not vector or embedding-based semantic search. Memory extraction is model-assisted and should be reviewed by the user.

## Technology stack

| Technology | Role |
|---|---|
| Python | Application and business logic |
| Streamlit | Chat and memory-management UI |
| Groq API | LLM response generation, summarization, and memory extraction |
| SQLite | Conversation, summary, and memory persistence |
| Pydantic v2 | Validation of structured memory extraction output |
| NLTK | Basic text-processing utilities |
| pytest | Automated tests |
| python-dotenv | Local environment-variable loading |

The configured Groq model in the current code is `openai/gpt-oss-120b`. Model availability and API limits depend on the Groq account and service.

## Application screenshots

Add current screenshots to an `assets/` directory and update these links before publishing a portfolio release.

Suggested screenshots:
- Chat interface with a completed exchange.
- Conversation history and export controls.
- Manage Memories page with real saved memory records.
- Memory edit and delete confirmation states.

A short demo video can show: start a chat → share a durable fact → open Manage Memories → edit a memory → start a new conversation and ask a related question.

## Architecture

The Streamlit pages call the chat engine and repository layer. The chat engine coordinates input processing, context assembly, LLM requests, conversation persistence, memory retrieval, and best-effort memory extraction.

```mermaid
flowchart TD
    U[User] --> UI[Streamlit chat page: app.py]
    U --> MUI[Streamlit memory page]
    UI --> CE[ChatEngine]
    CE --> IP[InputProcessor]
    CE --> LLM[LLMService]
    LLM <--> GROQ[Groq API]
    CE --> CR[ConversationRepository]
    CE --> MR[MemoryRetriever]
    CE --> ME[MemoryExtractor]
    ME <--> GROQ
    MR --> MEMR[MemoryRepository]
    ME --> MEMR
    CR --> DB[(SQLite)]
    MEMR --> DB
    MUI --> MEMR
```

### Main modules

| Module | Responsibility |
|---|---|
| `app.py` | Main Streamlit chat page and conversation navigation |
| `pages/2_Manage_Memories.py` | Memory review, category filtering, editing, and deletion |
| `chatbot/engine.py` | Orchestrates each chat turn, context, persistence, memory retrieval, and extraction |
| `chatbot/llm_service.py` | Groq chat completion and conversation summarization |
| `chatbot/processor.py` | Input validation, normalization, tokenization, and basic NLP helpers |
| `chatbot/conversation_repository.py` | Conversation/message CRUD, search, pending-message recovery, summaries, and checkpoints |
| `chatbot/memory_extractor.py` | Pydantic memory schemas and Groq-backed extraction |
| `chatbot/memory_repository.py` | SQLite CRUD for persistent user memories |
| `chatbot/memory_retriever.py` | Keyword-based ranking of memories relevant to a query |
| `chatbot/database.py` | SQLite connection and schema initialization |

More detailed component and data-flow diagrams are in [docs/architecture.md](docs/architecture.md).

## Database model

The SQLite database contains three tables:

- `conversations`: conversation title, summary, summary checkpoint, and creation time.
- `messages`: ordered user/assistant messages belonging to a conversation.
- `user_memories`: unique structured memory facts, category, confidence, timestamps, and an optional source conversation reference.

The memory-to-conversation foreign key uses `ON DELETE SET NULL`. A saved memory therefore survives deletion of its source conversation.

## Requirements

- Python 3.10 or newer (the project was developed and tested locally with Python 3.13.5).
- A Groq API key.
- Internet access for Groq API calls.

## Setup — Windows PowerShell

### 1. Clone the repository

```powershell
git clone https://github.com/aamirvns80/ai-chatbot.git
cd ai-chatbot
```

### 2. Create and activate a virtual environment

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, use the execution policy permitted on your machine or activate from Command Prompt:

```bat
.venv\Scripts\activate.bat
```

### 3. Install dependencies

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Configure the Groq API key

Copy `.env.example` to `.env` and replace the placeholder with your key:

```powershell
Copy-Item .env.example .env
```

The `.env` file should contain:

```env
GROQ_API_KEY=replace_with_your_groq_api_key
```

Create or manage an API key in the [Groq Console](https://console.groq.com/).

**Never commit `.env`, API keys, or database files.** The repository's `.gitignore` excludes these local files.

### 5. Run the application

```powershell
streamlit run app.py
```

Open the local URL printed by Streamlit, usually [http://localhost:8501](http://localhost:8501).

## Running tests

Run the complete suite from the repository root:

```powershell
pytest -v
```

The latest full local regression run recorded during development completed with **120 passed**. This is a recorded result, not a guarantee about a different checkout or environment; rerun the command to verify your current code.

Tests use a temporary SQLite database configured by `tests/conftest.py` through `CHATBOT_DB_PATH`. They should not read or modify the application's normal `chatbot.db`.

## Configuration and local data

- `GROQ_API_KEY`: required for live Groq requests.
- `CHATBOT_DB_PATH`: optional database path override. If unset, the application uses `chatbot.db` in the working directory.
- `.env`: local secrets and configuration; do not commit.
- `chatbot.db`: local conversation and memory data; do not commit.

## Known limitations and production considerations

This is a portfolio/learning application, not a production-hardened multi-user service.

Before exposing it to public users, consider:
- Authentication and per-user data isolation.
- Authorization checks for every conversation and memory operation.
- Rate limiting, abuse controls, and request-size limits.
- Explicit user controls for memory consent, review, retention, and deletion.
- Clear disclosure that conversation content is sent to Groq for model processing and memory extraction.
- Structured logging, monitoring, and operational error reporting.
- Database backup, migration, and recovery procedures.
- Deployment configuration, secrets management, and HTTPS.
- Stronger integration and UI tests.
- A review of memory extraction behavior for false positives and duplicate/overwritten facts.

Memory extraction is best-effort: if extraction or persistence fails, the chat response is designed to continue. Keyword retrieval can miss relevant memories when the query uses different wording.

## Project structure

```text
ai-chatbot/
├── chatbot/
│   ├── __init__.py
│   ├── conversation_repository.py
│   ├── database.py
│   ├── engine.py
│   ├── intent_detector.py
│   ├── llm_service.py
│   ├── memory.py
│   ├── memory_extractor.py
│   ├── memory_repository.py
│   ├── memory_retriever.py
│   ├── processor.py
│   └── response_generator.py
├── pages/
│   └── 2_Manage_Memories.py
├── tests/
│   ├── conftest.py
│   ├── test_conversation_repository.py
│   ├── test_database.py
│   ├── test_engine.py
│   ├── test_engine_memory.py
│   ├── test_intent_detector.py
│   ├── test_llm_service.py
│   ├── test_memory.py
│   ├── test_memory_extractor.py
│   ├── test_memory_extractor_service.py
│   ├── test_memory_repository.py
│   ├── test_memory_retriever.py
│   ├── test_processor.py
│   └── test_response_generator.py
├── docs/
│   ├── architecture.md
│   └── interview-preparation.md
├── app.py
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## Author

**Aamir Khan**  
GitHub: [@aamirvns80](https://github.com/aamirvns80)

## License

No license has been added. Unless a license is added, standard copyright restrictions apply; public visibility does not grant permission to reuse the code.
