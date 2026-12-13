# Nova AI — Architecture Notes

This document describes the implementation currently present in the repository. It is an architectural guide, not a claim that the application is production-ready.

## 1. Runtime components

```mermaid
flowchart TB
    Browser[User browser]
    ChatPage[Streamlit chat page: app.py]
    MemoryPage[Streamlit memory page]
    Engine[ChatEngine]
    Processor[InputProcessor]
    Context[Context assembly]
    LLMService[LLMService]
    Extractor[MemoryExtractor]
    Retriever[MemoryRetriever]
    ConversationRepo[ConversationRepository]
    MemoryRepo[MemoryRepository]
    SQLite[(SQLite database)]
    Groq[Groq API]

    Browser --> ChatPage
    Browser --> MemoryPage
    ChatPage --> Engine
    Engine --> Processor
    Engine --> Context
    Context --> Retriever
    Engine --> LLMService
    LLMService <--> Groq
    Engine --> Extractor
    Extractor <--> Groq
    Engine --> ConversationRepo
    Engine --> MemoryRepo
    Retriever --> MemoryRepo
    MemoryPage --> MemoryRepo
    ConversationRepo --> SQLite
    MemoryRepo --> SQLite
```

## 2. Responsibilities and boundaries

### Presentation layer
- `app.py` renders chat, conversation navigation, export, and retry controls.
- `pages/2_Manage_Memories.py` renders the memory dashboard and invokes repository operations.
- UI code should not contain raw SQL. Database operations belong in repository classes.

### Application orchestration
`ChatEngine` coordinates one chat turn:
1. Validate and normalize the incoming text.
2. Create a conversation only when the first valid message is sent.
3. Ensure the conversation does not already have an unanswered user message.
4. Persist the user message.
5. Load the conversation summary and recent complete exchanges.
6. Retrieve relevant saved memories and prepend them as a system-context message.
7. Ask `LLMService` for a response.
8. Persist the assistant response.
9. Attempt memory extraction and persistence as a best-effort operation.
10. Summarize older exchanges when the unsummarized-message threshold is exceeded.

The retry path follows the same response, persistence, and extraction principle for a pending user message.

### Integration services
- `LLMService` calls the configured Groq model for assistant responses and summaries.
- `MemoryExtractor` sends the completed exchange to Groq, asks for JSON output, parses it, and validates it with Pydantic.
- `MemoryRetriever` uses keyword overlap and confidence to rank stored memories. It does not use embeddings or a vector database.

### Persistence layer
- `ConversationRepository` owns conversation and message operations, including summary checkpoints and pending-message recovery.
- `MemoryRepository` owns persistent memory CRUD.
- `database.py` owns SQLite connection creation and schema initialization.

## 3. Chat request sequence

```mermaid
sequenceDiagram
    actor User
    participant UI as Streamlit
    participant Engine as ChatEngine
    participant CR as ConversationRepository
    participant MR as MemoryRetriever
    participant LLM as LLMService
    participant Groq
    participant Extractor as MemoryExtractor
    participant MemoryRepo as MemoryRepository

    User->>UI: Submit message
    UI->>Engine: process_message(text)
    Engine->>Engine: Validate and normalize
    Engine->>CR: Create conversation if needed
    Engine->>CR: Save user message
    Engine->>CR: Load summary and recent context
    Engine->>MR: Retrieve relevant memories
    MR->>MemoryRepo: get_all_memories()
    MemoryRepo-->>MR: Stored facts
    MR-->>Engine: Ranked matching facts
    Engine->>LLM: Generate response with context
    LLM->>Groq: Chat completion
    Groq-->>LLM: Assistant response
    LLM-->>Engine: Response text
    Engine->>CR: Save assistant response
    Engine->>Extractor: Extract facts from completed exchange
    Extractor->>Groq: Structured JSON extraction request
    Groq-->>Extractor: JSON response
    Extractor-->>Engine: Pydantic-validated facts
    Engine->>MemoryRepo: Save facts with confidence >= 0.80
    Engine-->>UI: Response
    UI-->>User: Render assistant response
```

Memory extraction and saving are deliberately best-effort. If those steps fail, the assistant response should still be returned to the user.

## 4. SQLite entity relationship diagram

```mermaid
erDiagram
    CONVERSATIONS ||--o{ MESSAGES : contains
    CONVERSATIONS o|--o{ USER_MEMORIES : source_for

    CONVERSATIONS {
        INTEGER id PK
        TEXT title
        TEXT summary
        INTEGER last_summarized_message_id
        TIMESTAMP created_at
    }

    MESSAGES {
        INTEGER id PK
        INTEGER conversation_id FK
        TEXT role
        TEXT content
        TIMESTAMP created_at
    }

    USER_MEMORIES {
        INTEGER id PK
        TEXT memory_key UK
        TEXT memory_value
        TEXT category
        INTEGER source_conversation_id FK
        REAL confidence
        TIMESTAMP created_at
        TIMESTAMP updated_at
    }
```

### Important data rules
- `messages.conversation_id` references the owning conversation.
- `user_memories.memory_key` is unique; saving an existing key updates that record.
- Memory confidence is constrained to the range 0.0–1.0.
- `user_memories.source_conversation_id` is nullable and uses `ON DELETE SET NULL`. Deleting a conversation does not delete its memory.
- Tests set `CHATBOT_DB_PATH` to a temporary database. The test suite should not operate on the normal local `chatbot.db`.

## 5. Context and summarization policy

- The chat engine retains up to five complete exchanges in its working conversation context.
- A pending user message is handled separately so an unanswered message can be retried.
- The LLM service limits the conversation messages passed to the model to the latest ten messages.
- When more than ten unsummarized messages accumulate, the engine asks the LLM service for an updated summary.
- The summary and last-summarized message ID are persisted together.

These are two different limits: the chat engine's exchange window and the LLM service's final message cap.

## 6. Memory extraction and retrieval policy

### Extraction
- The extractor receives a completed user/assistant exchange.
- The prompt instructs the model to use user messages as evidence; assistant messages are context only.
- The allowed categories are `profile`, `goal`, `preference`, `project`, and `skill`.
- Pydantic validates keys, values, categories, confidence, and unexpected fields.
- The engine saves facts only when confidence is at least 0.80.
- The extraction prompt excludes credentials and sensitive account details.

### Retrieval
- Query and memory text are tokenized into lowercase alphanumeric terms.
- A memory matches when its key, value, or category shares tokens with the query.
- Results are ranked by matched-token count and then confidence.
- Up to five memories are returned by default.
- This is lexical matching. It can miss semantically related wording with no shared tokens.

## 7. Failure handling

| Failure | Current behavior |
|---|---|
| Empty/invalid user input | Rejected before conversation creation |
| Previous unanswered user message | New message blocked until retry |
| LLM response generation failure | User message remains persisted and can be retried |
| Memory retrieval failure | Chat continues without memory context |
| Memory extraction failure | Chat response remains available; warning is logged |
| Individual memory save failure | Other chat behavior continues; warning is logged |
| Memory page read failure | UI displays a load error |

## 8. Security and deployment boundaries

Current application characteristics:
- Local Streamlit application.
- One local SQLite database by default.
- Groq API key loaded from environment configuration.
- No authentication or multi-user authorization layer is implemented.
- No per-user tenant boundary is implemented.
- Chat content is sent to Groq for generation and extraction.

Before public deployment, add authentication, per-user authorization and data isolation, rate limiting, explicit memory controls/consent, retention and deletion policies, observability, secure deployment configuration, and backup/recovery procedures.
