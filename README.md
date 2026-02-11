# LangGraph Chatbot

A Streamlit chatbot powered by LangGraph + OpenAI, with tool calling (stock price + MCP tools), SQLite conversation memory, and optional image analysis using Google Gemini.

## What This Project Contains

- `backend_langgraph.py`: LangGraph workflow, tool wiring, MCP client integration, SQLite checkpointer, and thread retrieval helpers.
- `frontend_streaming.py`: Main Streamlit app with:
  - multi-thread chat sessions
  - streaming assistant responses
  - tool-status UI while tools run
  - image upload and Gemini-based image analysis
- `frontend.py`: Older/simple Streamlit frontend (non-streaming).
- `image_processing.py`: Standalone image-to-text helper using Gemini.
- `main.py`: Minimal placeholder entrypoint.

## Features

- LangGraph stateful chatbot with persisted threads (`chatbot.db`)
- Tool-calling support:
  - built-in stock price tool (Alpha Vantage)
  - external MCP tools from configured servers
- Streamlit chat UI with per-thread history
- Image upload + analysis, then chat with image context

## Tech Stack

- Python 3.10+
- Streamlit
- LangGraph / LangChain
- OpenAI chat model via `langchain-openai`
- SQLite checkpointer (`langgraph-checkpoint-sqlite`)
- Google Gemini (`google-genai`) for image analysis

## Setup

1. Create and activate a virtual environment.
2. Install dependencies from `pyproject.toml` (using your preferred tool, e.g. `uv` or `pip`).
3. Create a `.env` file in the project root.

Recommended environment variables:

```env
OPENAI_API_KEY=your_openai_key
MCP_API_KEY=your_mcp_key
GEMINI_API_KEY=your_gemini_key
ALPHAVANTAGE_API_KEY=your_alpha_vantage_key
```

Note: current code contains hardcoded API keys in some files; move all secrets to `.env` before production use.

## Run

Main app (streaming UI):

```bash
streamlit run frontend_streaming.py
```

Legacy/simple UI:

```bash
streamlit run frontend.py
```

## How It Works

1. User sends a message in Streamlit.
2. `frontend_streaming.py` sends it to `chatbot.astream(...)`.
3. `backend_langgraph.py` runs `chat_node` with tool-binding.
4. If the model requests a tool, `ToolNode` executes it and loops back to chat.
5. Messages and thread checkpoints are persisted in SQLite.

## Current Code Review Notes

During review, these important issues were found:

1. `frontend.py` uses `message_history` key when invoking the graph, but backend state expects `messages`.
2. API keys are hardcoded in `frontend_streaming.py` and `image_processing.py`.
3. `pyproject.toml` is missing explicit dependencies used in code (for example `requests`, `aiosqlite`, and `langchain-mcp-adapters`).
4. Sidebar emoji text shows encoding artifacts in `frontend_streaming.py` (display strings are garbled).

## Suggested Next Fixes

1. Replace hardcoded secrets with environment-variable lookups.
2. Normalize graph input/output keys to `messages` everywhere.
3. Update dependencies in `pyproject.toml` to match actual imports.
4. Clean up UI text encoding and remove unused files/functions where appropriate.

## Project Structure

```text
.
|- backend_langgraph.py
|- frontend_streaming.py
|- frontend.py
|- image_processing.py
|- main.py
|- pyproject.toml
|- README.md
|- chatbot.db* / chatbot_history.db* (SQLite files)
|- uploads/
```