# AI Chatbot Application

An AI-powered conversational chatbot built with Python, Streamlit, Groq, SQLite, and NLTK. The application provides a web-based chat interface, persistent conversation history, and conversation summarization to help retain useful context across longer chats.

## Features

- **LLM-powered responses:** Generates conversational responses using the Groq API.
- **Streamlit interface:** Provides an interactive browser-based chat experience.
- **Persistent conversations:** Stores conversations and messages in SQLite so they remain available after the application restarts.
- **Conversation management:** Create, view, and switch between conversations.
- **Conversation summarization:** Summarizes older exchanges and stores a summary with a message checkpoint.
- **Context management:** Combines the saved summary with recent conversation messages when preparing an LLM request.
- **Failure recovery:** Keeps unanswered user messages available for retry if response generation fails.
- **Basic NLP:** Includes text cleaning, tokenization, stop-word removal, punctuation removal, and lemmatization using NLTK.
- **Automated tests:** Uses pytest to test the chatbot components and conversation workflows.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Application logic |
| Streamlit | Web user interface |
| Groq API | LLM response generation and summarization |
| SQLite | Persistent conversation storage |
| NLTK | Basic natural language processing |
| pytest | Automated testing |
| python-dotenv | Loading environment variables |

## Project Structure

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
│   ├── processor.py
│   └── response_generator.py
├── tests/
│   ├── __init__.py
│   ├── test_conversation_repository.py
│   ├── test_database.py
│   ├── test_engine.py
│   ├── test_intent_detector.py
│   ├── test_llm_service.py
│   ├── test_memory.py
│   ├── test_processor.py
│   └── test_response_generator.py
├── app.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Requirements

- Python 3.10 or newer
- A Groq API key
- Internet connection for Groq API requests

## Installation

### 1. Clone the repository

```powershell
git clone https://github.com/aamirvns80/ai-chatbot.git
cd ai-chatbot
```

### 2. Create and activate a virtual environment

Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks script execution, use the activation method permitted by your local execution policy, or run the commands from Command Prompt:

```bat
.venv\Scripts\activate.bat
```

### 3. Install dependencies

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Configure the Groq API key

Create a file named `.env` in the project root:

```env
GROQ_API_KEY=your_groq_api_key_here
```

Get an API key from the [Groq Console](https://console.groq.com/).

Do not commit your `.env` file or share your API key. The repository's `.gitignore` is configured to exclude environment files.

### 5. Run the application

```powershell
streamlit run app.py
```

Streamlit will print a local URL in the terminal (usually http://localhost:8501). Open it in your browser.

## Running Tests

Run the complete test suite from the project root:

```powershell
pytest -v
```

### Latest test result

The project test run recorded during development completed with **62 passed** in **8.29 seconds**. This is the result of that recorded run; rerun the command above to verify the current checkout and environment.

## High-Level Architecture

The following diagram shows the main request and persistence paths.

```mermaid
flowchart TD
    U[User] --> UI[Streamlit UI<br/>app.py]
    UI --> CE[ChatEngine<br/>chatbot/engine.py]

    CE --> IP[InputProcessor<br/>chatbot/processor.py]
    CE --> LS[LLMService<br/>chatbot/llm_service.py]
    LS --> G[Groq API<br/>response and summary generation]

    CE --> CR[ConversationRepository<br/>chatbot/conversation_repository.py]
    CR --> DB[(SQLite Database<br/>chatbot/database.py)]

    DB --> CR
    CR --> CE
    G --> LS
    LS --> CE
    CE --> UI
    UI --> U
```

### Main components

1. **Streamlit UI (`app.py`)** receives user input and displays conversation messages.
2. **Chat engine (`chatbot/engine.py`)** coordinates input processing, conversation context, LLM calls, and persistence.
3. **Input processor (`chatbot/processor.py`)** cleans and prepares text and provides basic NLP utilities.
4. **LLM service (`chatbot/llm_service.py`)** calls Groq to generate responses and conversation summaries.
5. **Conversation repository (`chatbot/conversation_repository.py`)** reads and writes conversations, messages, summaries, and summary checkpoints.
6. **SQLite database (`chatbot/database.py`)** provides persistent local storage.

### Conversation and summarization flow

1. A user sends a message through the Streamlit interface.
2. The chat engine processes the input and stores the user message.
3. The engine retrieves the saved summary and eligible recent conversation messages.
4. The LLM service sends the context to Groq and receives a response.
5. The assistant response is stored in SQLite and displayed in the interface.
6. When enough unsummarized messages accumulate, the LLM service creates an updated summary. The summary and its message checkpoint are saved together so the checkpoint does not advance independently of the summary.

If response generation fails after a user message has been stored, the pending message can be retried rather than inserted again.

## Configuration and Data

- The Groq API key is read from the `GROQ_API_KEY` environment variable.
- The SQLite database is created locally by the application.
- Local database files and environment files should remain untracked.
- API availability, model availability, and usage limits depend on the Groq account and service.

## Current Scope and Limitations

This is an educational and portfolio project demonstrating LLM integration, basic NLP, persistent chat history, summarization, error handling, and automated testing. It is not presented as a production-hardened service. Before production deployment, add appropriate authentication, rate limiting, privacy controls, observability, deployment configuration, and stronger operational safeguards.

## Application Screenshots

### Chat Interface and Conversation History

![AI Chatbot Interface](assets/home.png)

### AI-Generated Responses

![AI Chatbot Response](assets/response.png)

## Author

**Aamir Khan**

GitHub: [@aamirvns80](https://github.com/aamirvns80)

## License

No license has been added yet. Unless a license is added, the repository is publicly viewable but standard copyright restrictions still apply.
