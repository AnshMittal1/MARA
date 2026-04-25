# MARA: Multi-Agent Research Assistant

MARA is a highly autonomous, local-first AI research platform architected on LangGraph. It is designed to act as a self-correcting research proxy. When provided a query, MARA automatically routes tasks between specialized agents (Web Search, Local Document Analyst, and Critic) by utilizing the Model Context Protocol (MCP) to tap into live data.

## Project Architecture

The system is built sequentially across 6 logical phases:

1. **State Graph Backbone (`graph/`)**: A LangGraph `StateGraph` that manages cyclical research steps spanning data ingestion, verification, and synthesis by routing a global `ResearchState` dictionary.
2. **MCP Tool Servers (`mcp_servers/`)**: Isolated `FastMCP` servers converting raw Python APIs (Tavily, ArXiv, Wikipedia) into standardized agent-agnostic tools. 
3. **Local RAG Memory (`rag/`)**: A complex dual-search system pulling local PDFs. It uses `FAISS` with `all-MiniLM-L6-v2` dense embeddings, layered with `rank-bm25` terminology matching, and filtered strictly via a `ms-marco` sentence-transformer Cross-Encoder.
4. **Autonomous AI Agents (`agents/`)**: Fully functional ReAct logic loops routed to `OpenRouter` (`ChatOpenAI`). Implements a Pydantic-powered Critic Agent that strictly enforces verification and halts hallucinated claims via 0.0-1.0 confidence grading loops.
5. **FastAPI Background Server (`api/`)**: Evaluates incoming REST traffic, instantaneously allocating long-running AI research loops to non-blocking `BackgroundTasks`, avoiding socket timeouts heavily seen in naive AI development.
6. **Streamlit UI (`frontend/`)**: An elegant, dynamic polling GUI offering chat history persistence and animated state routing natively resolving Markdown output arrays.

## Installation & Setup

1. **Clone & Virtual Environment**
   ```bash
   python -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```

2. **Environment Variables**
   Fill out your keys by cloning `.env.example` into `.env`. 
   *Note: Using completely free OpenRouter models (like `openai/gpt-oss-120b:free`) is supported, but ensure your account has sufficient validation to avoid the `402 Insufficient credits` block.*

3. **Ingest your Local Data**
   Place any PDF documents you want the Document Analyst to query inside the `data/` folder, then run the indexer mathematically:
   ```bash
   python scripts/ingest_documents.py
   ```

## Running the Application

### Option A: Fully Containerized (Docker)
The easiest way to launch the entire stack:
```bash
docker compose up --build
```
*Access the chat interface at: `http://localhost:8501`*

### Option B: Local Terminals
For rapid development, run the services side-by-side using two terminal windows:

**Terminal 1 (Backend API):**
```bash
source .venv/bin/activate
uvicorn api.main:app --host 0.0.0.0 --port 8000 --reload
```
**Terminal 2 (Frontend App):**
```bash
source .venv/bin/activate
API_URL="http://localhost:8000" streamlit run frontend/app.py
```
*Access the chat interface at: `http://localhost:8501`*

## Current Status
This system has proven resilient across end-to-end Pydantic validation tests, live Internet lookups, and robust multi-round agent looping. 