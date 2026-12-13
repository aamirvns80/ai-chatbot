# Nova AI — Python Backend Developer Interview Preparation

Use this guide to explain the project you built. Answer in your own words first; then compare your answer with the talking points. Do not claim features that are not implemented.

## 1. 60–90 second project introduction

"Nova AI is a Python chatbot application built with Streamlit, Groq, and SQLite. It supports persistent conversations, conversation summaries, retrying unanswered messages, and structured user memories that can be reused across separate conversations.

I separated responsibilities into an orchestration layer, service classes, and repository classes. ChatEngine coordinates the request lifecycle. LLMService communicates with Groq. MemoryExtractor validates structured model output with Pydantic. ConversationRepository and MemoryRepository isolate SQLite operations.

I also wrote automated tests with pytest. The latest full regression run during development completed with 120 passing tests. The project is a portfolio application, not yet a production-ready multi-user service."

## 2. Architecture questions

### Q1. Why did you introduce a ChatEngine?
**Talking points**
- It coordinates the use case rather than placing all workflow logic in Streamlit.
- It controls validation, persistence, context assembly, model calls, retries, and memory integration.
- It makes orchestration testable without requiring the UI.

### Q2. What is the repository pattern, and where did you use it?
**Talking points**
- A repository provides a focused interface for reading and writing persisted data.
- ConversationRepository owns conversations/messages/summaries.
- MemoryRepository owns user-memory CRUD.
- The UI and engine do not need to know the SQL statement details.
- This reduces coupling between business logic and database access.

### Q3. Why SQLite?
**Talking points**
- It is embedded, file-based, and requires no separate database server.
- It is suitable for a local single-user portfolio application.
- It supports transactions, constraints, indexes, and foreign keys.
- For a multi-user deployed service, evaluate PostgreSQL and a migration strategy.

### Q4. How does lazy conversation creation work?
**Talking points**
- ChatEngine starts with a nullable conversation ID.
- It validates the input before creating a conversation.
- The first valid message creates the conversation.
- This avoids empty records from opening the app or starting a blank chat.

## 3. LLM integration questions

### Q5. How does a user message reach the LLM?
**Talking points**
1. Streamlit passes the message to ChatEngine.
2. InputProcessor validates and normalizes it.
3. The engine persists the user message.
4. The engine loads summary and recent exchanges.
5. Relevant memories are retrieved and added as context.
6. LLMService sends the assembled messages to Groq.
7. The assistant response is saved and returned to the UI.

### Q6. Why keep LLMService separate?
**Talking points**
- It isolates provider-specific API calls.
- The engine can coordinate the use case without embedding SDK details.
- It gives tests a clear seam to mock model responses.
- A future provider change can be localized, although prompt and response behavior still need compatibility testing.

### Q7. How do you manage context length?
**Talking points**
- ChatEngine keeps a bounded window of up to five complete exchanges.
- LLMService applies a further cap of ten conversation messages.
- Older exchanges can be summarized.
- The summary checkpoint records which messages have been summarized.
- These are message-window controls, not a precise token-budget implementation.

## 4. Persistent memory questions

### Q8. How is persistent memory different from conversation history?
**Talking points**
- Conversation history stores the actual messages in a conversation.
- User memory stores selected structured facts that can be reused across conversations.
- Memories are stored in a separate table.
- Deleting a source conversation sets the optional source reference to NULL; it does not delete the memory.

### Q9. How do you prevent the model from inventing user memories?
**Talking points**
- The extraction prompt requires explicit user-supported facts.
- Assistant messages are context only, not independent evidence.
- The extractor is instructed not to infer or speculate.
- Pydantic validates the returned JSON structure.
- The engine applies a minimum confidence threshold of 0.80.
- This reduces risk but does not guarantee that model extraction is always correct; users need review and deletion controls.

### Q10. Is memory retrieval semantic search?
**Correct answer**
"No. The current implementation uses keyword overlap. It tokenizes the query and each memory's key, value, and category, then ranks memories by the number of shared tokens and confidence. Embedding-based retrieval is a possible future improvement, but it is not implemented."

### Q11. Why use Pydantic for extraction?
**Talking points**
- Model output is untrusted external data.
- Pydantic validates required fields, allowed categories, key format, and confidence range.
- Extra fields are rejected.
- Invalid JSON or invalid structures fail extraction rather than being stored as trusted facts.

## 5. Reliability and testing questions

### Q12. What happens if Groq is unavailable after the user message is saved?
**Talking points**
- The user message remains in SQLite.
- The conversation is left with a pending user message.
- The UI can offer a retry.
- The retry path generates and persists the assistant response without inserting the user message again.

### Q13. What happens if memory extraction fails?
**Talking points**
- Extraction is best-effort.
- The engine logs the failure and does not discard the assistant response.
- Memory retrieval failure also allows the chat to continue without memory context.

### Q14. How do you isolate tests from the real database?
**Talking points**
- tests/conftest.py creates a temporary directory.
- It sets CHATBOT_DB_PATH to a temporary SQLite file.
- database.py reads that environment variable.
- The temporary test database is removed after the test session.
- This protects the local application database from test mutations.

### Q15. What does the test suite cover?
**Talking points**
- Repository operations and database constraints.
- Input processing and intent detection.
- ChatEngine behavior, context, retry, and summarization.
- Memory schema validation, extraction service, persistence, retrieval, and cross-conversation integration.
- The latest full recorded run was 120 passed; rerun pytest on the checkout being demonstrated.

## 6. Trade-offs and limitations to explain honestly

- The UI is Streamlit, not a separate React frontend and REST API backend.
- SQLite is appropriate for this local project but not a complete multi-user production data architecture.
- There is no authentication or per-user data isolation.
- Retrieval is keyword-based, not vector search.
- Memory extraction depends on an external model and may make mistakes.
- The app sends conversation content to Groq for model processing.
- There is no production deployment, monitoring, rate limiting, or comprehensive security layer in the current scope.
- UI edit/delete controls were implemented; manually verify them before claiming full acceptance testing.

## 7. Practical code walkthrough to rehearse

Be ready to open these files and explain one function in each:

| File | What to explain |
|---|---|
| `chatbot/engine.py` | `process_message`, `_add_memory_context`, `_extract_and_save_memories`, retry flow |
| `chatbot/llm_service.py` | Request construction, summary context, model call |
| `chatbot/conversation_repository.py` | Parameterized SQL, pending message query, summary checkpoint |
| `chatbot/memory_extractor.py` | Pydantic models, extraction prompt, JSON parsing |
| `chatbot/memory_repository.py` | UPSERT, transaction, update, delete |
| `chatbot/memory_retriever.py` | Tokenization and relevance ranking |
| `chatbot/database.py` | Connection lifecycle, schema, foreign key behavior |
| `tests/conftest.py` | Temporary database isolation |

## 8. Interview practice

Answer each question without reading the talking points. A strong answer should explain:
- What the component does.
- Why it exists.
- How data flows through it.
- What can fail.
- How you tested it.

Suggested first practice question:

**"Walk me through what happens from the moment a user submits a message until Nova AI returns and saves its response. Explain the responsibilities of Streamlit, ChatEngine, the repositories, and LLMService."**
