# AI Engineering Learning Journey

This repository documents my progression in AI engineering by building increasingly capable AI applications while learning the underlying concepts before introducing higher-level frameworks.

Instead of starting directly with libraries such as LangChain or FastAPI, I first implemented the core ideas manually and then gradually migrated to modern tooling. Each phase is preserved to show the evolution from simple API usage to a modular backend application.

> **Note**
>
> This repository intentionally preserves every implementation phase instead of replacing previous versions. The goal is to document the learning progression and compare manual implementations with framework-based solutions.

---

# Repository Structure

```text
.

├── phase_1/
├── phase_2/
├── phase_3/
├── phase_4/
│
├── requirements.txt
├── README.md
├── .gitignore
└── .env (not committed)
```

---

# Learning Progression

## Phase 1 — Gemini API Fundamentals

A small introductory project created while learning how to interact with Google's Gemini API.

### Topics Covered

- Gemini API integration
- Prompt construction
- Sentiment analysis example
- Raw HTTP requests using Python

---

## Phase 2 — Manual Retrieval-Augmented Generation (RAG)

Implemented the core components of a Retrieval-Augmented Generation (RAG) system without using orchestration frameworks.

### Features

- Manual text chunking with configurable overlap
- Embedding generation using the Gemini Embedding API (raw HTTP requests)
- Embedding storage using JSON
- Manual cosine similarity retrieval using NumPy
- Context-grounded answer generation
- Manual tool routing
    - RAG
    - Calculator
    - Wikipedia
- LLM-as-a-Judge evaluation pipeline
- Incremental evaluation logging
- Retry with Gemini retryDelay

This phase focuses on understanding how retrieval systems work internally before introducing higher-level abstractions.

---

## Phase 3 — LangChain Migration

Migrated the manual RAG implementation to LangChain while preserving the same retrieval workflow.

### Features

- GoogleGenerativeAIEmbeddings
- FAISS Vector Store
- ChatPromptTemplate
- Stuff Documents Chain
- Retrieval Chain
- Persistent FAISS vector store
- Modular project structure

The objective of this phase was to understand what LangChain abstracts compared to a manual implementation.

---

## Phase 4 — Production-Oriented RAG Backend

Phase 4 evolves the RAG system into a modular, multi-user backend application with persistent document storage, vector retrieval, and conversation management.

The focus is on building a maintainable backend architecture with clear separation between API endpoints, business logic, database operations, and infrastructure.

### Implemented Features

**API and Application Layer**
- FastAPI REST API
- Request validation and response models using Pydantic
- Automatic Swagger/OpenAPI documentation
- Health-check endpoint
- Centralized exception handling
- Request ID generation and request-level logging
- Application-wide logging configuration

**Authentication and Reliability**
- API-key authentication
- API keys stored as SHA-256 hashes rather than plaintext
- User identification and ownership-based resource access
- Rate limiting using SlowAPI
- Database session management through FastAPI dependencies

**Database and Persistence**
- PostgreSQL integration
- SQLAlchemy ORM
- Alembic database migrations
- pgvector for vector storage and similarity search
- Persistent users, documents, document chunks, conversations, and messages
- Foreign-key relationships and cascade-delete behavior
- Unique constraint on stored API-key hashes

**Document Management and Ingestion**
- TXT, Markdown, and PDF document loading
- Document upload with file-type and size validation
- Local file storage using generated storage keys
- Recursive text splitting with configurable chunk size and overlap
- Embedding generation using Gemini
- Document and chunk persistence in PostgreSQL
- Document listing with pagination
- Ownership-checked document retrieval and deletion
- Transaction rollback and error handling during ingestion

**Retrieval and RAG**
- PostgreSQL-backed dense vector retrieval
- Gemini query embeddings
- Cosine-distance similarity search using pgvector
- User-isolated retrieval through database-level filtering
- Context construction from retrieved document chunks
- Context-grounded answer generation using Gemini
- Fallback response when usable retrieval context is unavailable

**Conversation Management**
- Persistent conversation creation and listing
- Ownership-checked conversation retrieval
- Persistent user, assistant, and system messages
- Paginated conversation message retrieval
- Conversation timestamp updates when new messages are added

**Testing**
- Initial unit tests for RAG orchestration
- Tests covering empty retrieval results, empty context, embedding failures, retrieval failures, and successful answer generation

### Current Architecture

```text
Client
  |
  v
FastAPI Application
  |
  +-- API Key Authentication
  |
  +-- Request Validation / Request ID Middleware
  |
  +-- API Endpoints
  |     |
  |     +-- Document Management
  |     +-- Document Upload / Ingestion
  |     +-- RAG Question Answering
  |     +-- Conversation Management
  |     +-- Message Management
  |
  +-- Service Layer
  |     |
  |     +-- Document Loading and Ingestion
  |     +-- Document Management
  |     +-- RAG Orchestration
  |     +-- Conversation Services
  |
  +-- Repository Layer
  |
  +-- PostgreSQL + pgvector
        |
        +-- Users
        +-- Documents
        +-- Document Chunks and Embeddings
        +-- Conversations
        +-- Messages

RAG Retrieval Flow
  |
  +-- Embed User Query (Gemini)
  |
  +-- PostgreSQL / pgvector
  |     |
  |     +-- User-Isolated Dense Retrieval
  |
  +-- Retrieved Context
  |
  +-- Gemini Answer Generation
```

**Current implementation note:** Document ingestion currently runs synchronously, and uploaded originals are stored locally. Background workers, cloud object storage, hybrid retrieval, and agentic execution are planned improvements rather than implemented capabilities.

# Technologies Used

- Python
- Google Gemini API
- NumPy
- Requests
- LangChain
- FAISS
- FastAPI
- Pydantic
- PostgreSQL
- pgvector
- SQLAlchemy
- Alembic
- Psycopg
- SlowAPI
- Pytest
- python-dotenv
- Wikipedia API

# Running the Repository

## 1. Clone the Repository

```bash
git clone https://github.com/Gokul-m-2000/agentic-rag-assistant.git

cd agentic-rag-assistant
```

---

## 2. Install Dependencies

```bash
pip install -r requirements.txt
```

---

## 3. Create a `.env` File

Create a `.env` file in the repository root.

```text
# Phase 1–3, if required by their configurations
GEMINI_API_KEY=your_gemini_api_key

# Phase 4
GOOGLE_API_KEY=your_google_api_key
DATABASE_URL=postgresql+psycopg://username:password@localhost:5432/ai_assistant
```

Do not commit the `.env` file. It contains credentials and local configuration.

# Running Phase 1

Navigate to the Phase 1 directory.

```bash
cd phase_1
python main.py
```

---

# Running Phase 2

Navigate to the Phase 2 directory.

```bash
cd phase_2
```

Build the embedding index (one-time).

```bash
python build_index.py
```

This generates

```text
data/embeddings.json
```

Run the assistant.

```bash
python main.py
```

### Evaluation

Generate answers

```bash
python evaluation/build_run_results.py
```

Run the evaluator

```bash
python evaluation/evaluator.py
```

Generated files

```text
evaluation/run_results.json
evaluation/eval_results.json
evaluation/eval_log.txt
```

---

# Running Phase 3

Navigate to the Phase 3 directory.

```bash
cd phase_3
```

Build the vector store.

```bash
python build_index.py
```

Run the assistant.

```bash
python main.py
```

---

# Running Phase 4

Navigate to the Phase 4 directory.

```bash
cd phase_4
```

## 1. Configure PostgreSQL

Make sure PostgreSQL is running and the `ai_assistant` database has been created.

Ensure the pgvector extension is installed and available in the database.

## 2. Configure Environment Variables

Create a `.env` file in the repository root (the same directory as `README.md`).

```text
GOOGLE_API_KEY=your_google_api_key
DATABASE_URL=postgresql+psycopg://username:password@localhost:5432/ai_assistant
```

Replace the example values with your actual credentials.

Do not commit the `.env` file.

## 3. Create and Activate a Virtual Environment

You should be in the `phase_4` directory at this point. Navigate to the repository root:

```bash
cd ..
```

Create the virtual environment:

```bash
python -m venv venv
```

Activate it in Windows Git Bash:

```bash
source venv/Scripts/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Navigate back to the Phase 4 directory:

```bash
cd phase_4
```
```

## 4. Apply Database Migrations

From the `phase_4` directory:

```bash
python -m alembic upgrade head
```

## 5. Start the FastAPI Application

```bash
python -m uvicorn main:app --reload
```

## 6. Open API Documentation

Visit:

```text
http://127.0.0.1:8000/docs
```

FastAPI automatically generates interactive Swagger documentation for the available endpoints.

# Generated Files

The following files and directories are generated during execution and are intentionally excluded from version control.

### Phase 2

- `data/embeddings.json`
- `evaluation/run_results.json`
- `evaluation/eval_results.json`
- `evaluation/eval_log.txt`

### Phase 3

- `vector_store/`

### Phase 4

- `logs/`
- `data/`
- `uploads/`

# Engineering Decisions

Some implementation choices were made intentionally for learning purposes.

- Used raw HTTP requests before official SDKs to understand the Gemini API contract.
- Implemented manual document chunking before using LangChain abstractions.
- Implemented cosine similarity manually before introducing FAISS.
- Built a complete manual RAG pipeline before migrating to LangChain.
- Preserved every learning phase instead of replacing earlier implementations.
- Introduced FastAPI only after understanding the retrieval pipeline.

---

# Current Status

### Completed

**Earlier Phases**
- Gemini API integration
- Manual RAG implementation
- Manual tool routing
- LLM-as-a-Judge evaluation pipeline
- LangChain migration
- FAISS vector store integration

**Phase 4**
- FastAPI backend and API documentation
- Pydantic request validation and response models
- Application logging and request ID middleware
- Centralized exception handling
- API-key authentication and hashed key storage
- SlowAPI rate limiting
- PostgreSQL integration
- SQLAlchemy ORM integration
- Alembic database migrations
- pgvector integration
- User, document, and document-chunk persistence
- Document loading for TXT, Markdown, and PDF
- Document upload and validation
- Document listing, retrieval, and deletion
- Gemini embedding integration
- Document splitting and embedding pipeline
- PostgreSQL-backed dense vector retrieval
- User-isolated retrieval
- Cosine-distance similarity search
- Context construction and Gemini answer generation
- RAG fallback handling
- Conversation and message persistence APIs
- Conversation ownership checks and pagination
- Initial RAG orchestration unit tests

### Currently Building

- Measurable RAG evaluation baseline
- Retrieval quality improvements and evaluation-driven tuning
- Improved ingestion reliability and document-processing workflow

### Future Improvements

**Retrieval and RAG**
- Hybrid semantic and keyword retrieval
- Reranking
- Query rewriting where evaluation justifies it
- Retrieval thresholds and improved relevance filtering
- Advanced chunking strategies
- RAG evaluation using metrics and test datasets

**Infrastructure and Reliability**
- Object storage for original documents
- Background document processing
- Redis-backed rate limiting, caching, and job infrastructure
- Retry mechanisms and failure recovery
- Docker deployment

**Agentic Capabilities**
- LangGraph agentic layer
- RAG, SQL, and web tool routing
- Multi-step agent execution
- Agent state and persistence
- Agent evaluation and observability

# Acknowledgements

The learning approach followed throughout this repository emphasizes understanding the underlying concepts before relying on higher-level frameworks.