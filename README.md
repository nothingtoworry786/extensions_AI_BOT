<div align="center">
  <br/>
  <h1>🧠 Jarvis AI Research Assistant ⚡</h1>
  <p><strong>AI-powered browser companion for research, learning, and coding</strong></p>

  <p>
    <img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python 3.10+"/>
    <img src="https://img.shields.io/badge/FastAPI-0.104-009688?style=flat-square&logo=fastapi&logoColor=white" alt="FastAPI"/>
    <img src="https://img.shields.io/badge/TypeScript-5.3-3178C6?style=flat-square&logo=typescript&logoColor=white" alt="TypeScript"/>
    <img src="https://img.shields.io/badge/React-18.2-61DAFB?style=flat-square&logo=react&logoColor=black" alt="React 18"/>
    <img src="https://img.shields.io/badge/PostgreSQL-16-4169E1?style=flat-square&logo=postgresql&logoColor=white" alt="PostgreSQL 16"/>
    <img src="https://img.shields.io/badge/pgvector-✓-48BB78?style=flat-square&logo=postgresql&logoColor=white" alt="pgvector"/>
    <img src="https://img.shields.io/badge/LangGraph-0.0.30-FF6B6B?style=flat-square" alt="LangGraph"/>
    <img src="https://img.shields.io/badge/Chrome_Extension-✓-4285F4?style=flat-square&logo=googlechrome&logoColor=white" alt="Chrome Extension"/>
    <img src="https://img.shields.io/badge/license-MIT-blue?style=flat-square" alt="MIT License"/>
  </p>

  <br/>
</div>

---

## 📋 Table of Contents

- [Overview](#-overview)
- [Features](#-features)
- [Architecture](#-architecture)
- [Prerequisites](#-prerequisites)
- [Quick Start](#-quick-start)
- [Detailed Setup](#-detailed-setup)
  - [1. Clone & Environment Setup](#1-clone--environment-setup)
  - [2. Start PostgreSQL with Docker](#2-start-postgresql-with-docker)
  - [3. Start the Backend Server](#3-start-the-backend-server)
  - [4. Build the Browser Extension](#4-build-the-browser-extension)
  - [5. Load Extension in Chrome](#5-load-extension-in-chrome)
  - [6. End-to-End Testing](#6-end-to-end-testing)
- [API Reference](#-api-reference)
- [Configuration](#-configuration)
- [Docker Commands](#-docker-commands)
- [Development](#-development)
- [Troubleshooting](#-troubleshooting)
- [License](#-license)

---

## 🌟 Overview

Jarvis AI is a full-stack AI research assistant that lives in your browser. It combines a **Chrome extension** frontend with a **FastAPI backend** featuring multi-agent orchestration via **LangGraph**, vector search via **PostgreSQL + pgvector**, and support for Groq/OpenAI LLMs.

**What it can do:**
- Summarize any webpage or article instantly
- Conduct deep research on topics with source tracking
- Explain complex content in easy-to-understand terms
- Analyze code and GitHub repositories
- Transcribe and analyze YouTube videos
- Take and manage smart notes linked to your research
- Stream AI responses in real-time via WebSocket

---

## ✨ Features

| Feature | Description |
|---------|-------------|
| **Multi-Agent Orchestration** | LangGraph-powered agents (Planner, Researcher, Lecturer, Coder, Browser) that auto-detect user intent |
| **Real-Time Streaming** | WebSocket-based streaming with SSE fallback for typewriter-effect responses |
| **Vector Search** | PostgreSQL with pgvector for semantic search and RAG-based context retrieval |
| **Smart Page Detection** | Auto-classifies pages as articles, videos, documentation, GitHub repos, or PDFs |
| **YouTube Integration** | Fetches and analyzes video transcripts for educational content |
| **GitHub Analysis** | Repository analysis, code review, and documentation generation |
| **PDF Parsing** | Extract and analyze content from PDF documents |
| **Notes Management** | Full CRUD for research notes with tagging and pinning |
| **Research Projects** | Structured deep-dive research with source tracking and findings |
| **Intent Classification** | Automatically detects user intent (summarize, research, code, explain, etc.) and routes to the right agent |
| **Futuristic UI** | Glassmorphism design with TailwindCSS, Framer Motion animations, and dark theme |

---

## 🏗 Architecture

```
extension_jarvas/
├── backend/                              # FastAPI + Python Backend
│   ├── app/
│   │   ├── api/                          # REST API routes
│   │   │   ├── auth.py                   #   Register, login, JWT
│   │   │   ├── chat.py                   #   Chat & streaming
│   │   │   ├── notes.py                  #   Notes CRUD
│   │   │   ├── research.py              #   Research projects
│   │   │   └── tools.py                 #   Tool execution
│   │   ├── agents/                       # LangGraph multi-agent system
│   │   │   ├── planner.py                #   High-level task planner
│   │   │   ├── researcher.py            #   Deep research agent
│   │   │   ├── lecturer.py              #   Educational explainer
│   │   │   ├── coder.py                 #   Code analysis agent
│   │   │   ├── browser.py               #   Browser interaction agent
│   │   │   ├── intent_classifier.py     #   Intent detection
│   │   │   ├── graph.py                 #   LangGraph workflow orchestration
│   │   │   └── llm.py                   #   LLM provider abstraction
│   │   ├── tools/                        # Tool registry
│   │   │   ├── web_search.py             #   Web search
│   │   │   ├── summarizer.py             #   Content summarization
│   │   │   ├── youtube_transcript.py     #   YouTube transcripts
│   │   │   ├── pdf_reader.py             #   PDF parsing
│   │   │   ├── github_analyzer.py        #   GitHub analysis
│   │   │   ├── browser_control.py        #   Browser automation
│   │   │   ├── calendar_tool.py          #   Calendar integration
│   │   │   ├── doc_parser.py             #   Documentation parsing
│   │   │   ├── notes_tool.py             #   Notes management
│   │   │   └── registry.py               #   Tool registry
│   │   ├── memory/                       # Vector store & RAG
│   │   │   ├── vector_store.py           #   pgvector operations
│   │   │   ├── embeddings.py            #   Sentence embeddings
│   │   │   ├── session_memory.py         #   Chat session memory
│   │   │   └── retriever.py             #   Context retrieval
│   │   ├── models/                       # SQLAlchemy database models
│   │   │   ├── user.py                   #   User & sessions
│   │   │   ├── conversation.py           #   Chat conversations
│   │   │   ├── note.py                   #   Notes & tags
│   │   │   └── research.py               #   Research projects
│   │   ├── websocket/                    # Real-time communication
│   │   │   └── manager.py               #   WebSocket connection manager
│   │   ├── config.py                     #   Application settings (pydantic)
│   │   ├── database.py                   #   DB init & lifecycle
│   │   └── main.py                       #   FastAPI app entry point
│   ├── alembic/
│   │   └── init.sql                      #   pgvector + UUID extensions
│   ├── requirements.txt
│   └── Dockerfile
│
├── browser-extension/                    # React + TypeScript + Plasmo
│   ├── src/
│   │   ├── components/                   # UI components
│   │   │   ├── Sidebar.tsx               #   Main sidebar panel
│   │   │   ├── ChatMessage.tsx           #   Message bubble with markdown
│   │   │   ├── CommandPalette.tsx        #   ⌘K command palette
│   │   │   ├── NotesPanel.tsx            #   Notes management UI
│   │   │   ├── ResearchPanel.tsx         #   Research project UI
│   │   │   ├── SettingsPanel.tsx         #   Settings panel
│   │   │   ├── TranscriptViewer.tsx      #   YouTube transcript viewer
│   │   │   ├── AIThinkingIndicator.tsx   #   Typing indicator
│   │   │   ├── FloatingButton.tsx        #   Floating action button
│   │   │   ├── ThemeToggle.tsx           #   Dark/light toggle
│   │   │   └── ToolManager.tsx           #   Tool execution UI
│   │   ├── hooks/                        # Custom React hooks
│   │   │   ├── useChat.ts                #   Chat state & streaming
│   │   │   ├── useStorage.ts             #   Chrome storage wrapper
│   │   │   └── useTab.ts                 #   Tab information
│   │   ├── services/                     # Core services
│   │   │   ├── api.ts                    #   REST API client
│   │   │   ├── messaging.ts              #   Chrome extension messaging
│   │   │   └── storage.ts               #   Local/chrome storage
│   │   ├── background/index.ts           # Service worker
│   │   ├── content/index.ts              # Content script (Readability)
│   │   ├── styles/global.css             # TailwindCSS + custom styles
│   │   ├── types/index.ts                # TypeScript type definitions
│   │   ├── popup.tsx                     # Extension popup
│   │   └── sidepanel.tsx                 # Side panel entry point
│   ├── package.json
│   ├── tailwind.config.js
│   ├── postcss.config.js
│   └── tsconfig.json
│
├── docker-compose.yml                    # Backend + PostgreSQL + pgvector
├── setup.sh                              # Automated setup script
└── .gitignore
```

---

## ✅ Prerequisites

| Tool | Version | Check Command |
|------|---------|---------------|
| **Python** | 3.10+ | `python --version` |
| **Node.js** | 18+ | `node --version` |
| **npm** or **pnpm** | recent | `npm --version` / `pnpm --version` |
| **Docker Desktop** | recent | `docker --version` |
| **Chrome/Chromium** | latest | — |
| **Git** | any | `git --version` |

> **Windows users:** This guide uses standard commands. If using PowerShell, replace `source venv/Scripts/activate` with `venv\Scripts\activate`.

---

## 🚀 Quick Start

```bash
# 1. Install Python dependencies
cd backend
python -m venv venv
source venv/Scripts/activate      # Windows (Git Bash)
pip install -r requirements.txt
cd ..

# 2. Install extension dependencies
cd browser-extension
npm install
cd ..

# 3. Start PostgreSQL
docker compose up -d postgres

# 4. Configure environment
cp backend/.env.example backend/.env
cp browser-extension/.env.example browser-extension/.env

# 5. Start the backend
cd backend
uvicorn app.main:app --reload --port 8000

# 6. In a new terminal, start the extension dev server
cd browser-extension
npm run dev
```

Then load `browser-extension/build/chrome-mv3-dev/` into Chrome at `chrome://extensions/`.

---

## 📖 Detailed Setup

### 1. Clone & Environment Setup

#### 1a. Create environment files

```bash
# Navigate to the project
cd extension_jarvas

# Copy backend .env (if it doesn't exist)
cp backend/.env.example backend/.env

# Copy extension .env (if it doesn't exist)
cp browser-extension/.env.example browser-extension/.env
```

> **Windows CMD users:** Use `copy` instead of `cp`.

#### 1b. Configure your API keys

Edit **`backend/.env`** with your keys:

```env
# REQUIRED: Get your Groq API key from https://console.groq.com/keys
GROQ_API_KEY=gsk_your_groq_api_key_here

# OPTIONAL: OpenAI fallback (only if you want OpenAI models)
OPENAI_API_KEY=sk-your-openai-key-here

# Keep the defaults below unless you changed Docker settings
DATABASE_URL=postgresql+asyncpg://jarvis:jarvis@localhost:5432/jarvis
DATABASE_URL_SYNC=postgresql+psycopg2://jarvis:jarvis@localhost:5432/jarvis
JWT_SECRET_KEY=change-me-in-production
```

> **No Groq API key?** Go to [console.groq.com](https://console.groq.com) → Sign up → Create API Key. It's free and gives you thousands of requests per day.

#### 1c. Install backend dependencies

```bash
cd backend
python -m venv venv

# Activate the virtual environment
source venv/Scripts/activate       # Windows (Git Bash)
# or: venv\Scripts\activate        # Windows CMD
# or: source venv/bin/activate     # macOS/Linux

pip install -r requirements.txt
cd ..
```

#### 1d. Install extension dependencies

```bash
cd browser-extension
npm install
# or: pnpm install
cd ..
```

---

### 2. Start PostgreSQL with Docker

The project uses **PostgreSQL with the pgvector extension** for vector similarity search and RAG.

```bash
# From the project root
docker compose up -d postgres
```

This starts PostgreSQL on port `5432` with:
- **User:** `jarvis`
- **Password:** `jarvis`
- **Database:** `jarvis`
- **pgvector extension** automatically enabled via `backend/alembic/init.sql`

**Verify it's running:**

```bash
docker ps --filter name=jarvis-postgres
```

You should see `jarvis-postgres` with status `Up` and port mapping `0.0.0.0:5432→5432/tcp`.

> **No Docker?** Use a local PostgreSQL instance with pgvector installed and update `DATABASE_URL` in `backend/.env` accordingly.

---

### 3. Start the Backend Server

#### 3a. Activate virtual environment & start

```bash
cd backend

# Ensure the virtual environment is activated
source venv/Scripts/activate       # Windows (Git Bash)

uvicorn app.main:app --reload --port 8000
```

You should see:
```
INFO:     Uvicorn running on http://127.0.0.1:8000
INFO:     Application startup complete.
INFO:     Database initialized (PostgreSQL + pgvector)
INFO:     Loaded 9 tools
```

#### 3b. Verify the backend

| URL | What to expect |
|-----|----------------|
| `http://localhost:8000/` | JSON with app name, version, links |
| `http://localhost:8000/api/health` | `{ "status": "healthy", ... }` |
| `http://localhost:8000/docs` | Interactive Swagger API documentation |

> **Keep this terminal open** — the backend must keep running for the extension to work.

---

### 4. Build the Browser Extension

In a **new terminal** (keep the backend running):

```bash
cd browser-extension
npm run dev
```

This builds the extension and watches for file changes. You'll see output like:
```
▲ Plasmo v0.84.0
✓ Building...
✓ Build complete
✓ Output: build/
```

The built extension is output to `browser-extension/build/chrome-mv3-dev/`.

---

### 5. Load Extension in Chrome

1. Open Chrome and navigate to `chrome://extensions/`
2. Toggle **"Developer mode"** ON (top-right corner)
3. Click **"Load unpacked"** (top-left)
4. Select the folder: **`extension_jarvas/browser-extension/build/chrome-mv3-dev/`**

You should see **"Jarvis AI Assistant"** in your extensions list.

**Pin it:** Click the puzzle piece icon in Chrome's toolbar → find "Jarvis AI Assistant" → click the pin icon 📌

---

### 6. End-to-End Testing

#### Test 1: Extension loads
- Click the Jarvis icon in Chrome's toolbar → the popup opens with quick actions

#### Test 2: Register an account
- Open the side panel (click extension icon → "Open Jarvis Assistant")
- Navigate to the **Login/Register** section
- Create an account (email + password)
- Your JWT token is stored automatically

#### Test 3: AI chat
- Navigate to any webpage (e.g., Wikipedia article)
- Open the Jarvis sidebar
- Type: *"Summarize this page"*
- The AI responds with context from the current page

#### Test 4: Automatic page summarization
- Navigate to any article, blog post, or documentation page
- Open the Jarvis sidebar
- The extension auto-detects page content and streams a summary in real-time

#### Test 5: WebSocket connection
- Open Chrome DevTools (`F12`) → Console
- Look for WebSocket connection messages
- Check `http://localhost:8000/api/health` for active connections

#### Test 6: Swagger UI
With the backend running, go to `http://localhost:8000/docs`:
1. **Register:** `POST /api/auth/register` → `{ "email": "test@example.com", "password": "test123" }`
2. **Authorize:** Click "Authorize" → paste `Bearer <your_token>` → Authorize
3. **Chat:** `POST /api/chat/send` → send a message → see the AI response
4. **Health:** `GET /api/health` → check server status

---

## 🔌 API Reference

### Authentication

| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| `POST` | `/api/auth/register` | Create account | ❌ |
| `POST` | `/api/auth/login` | Log in | ❌ |
| `GET` | `/api/auth/me` | Get current user | ✅ |
| `POST` | `/api/auth/logout` | Log out | ✅ |

### Chat & Summarization

| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| `POST` | `/api/chat/send` | Send chat message | ✅ |
| `GET` | `/api/chat/conversations` | List conversations | ✅ |
| `GET` | `/api/chat/conversations/{id}` | Get conversation history | ✅ |
| `DELETE` | `/api/chat/conversations/{id}` | Delete conversation | ✅ |
| `POST` | `/api/chat/summarize/stream` | Stream page summary (SSE) | ✅ |

### Notes

| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| `GET` | `/api/notes` | List all notes | ✅ |
| `POST` | `/api/notes` | Create a note | ✅ |
| `PUT` | `/api/notes/{id}` | Update a note | ✅ |
| `DELETE` | `/api/notes/{id}` | Delete a note | ✅ |

### Research

| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| `POST` | `/api/research/projects` | Create research project | ✅ |
| `GET` | `/api/research/projects` | List research projects | ✅ |
| `GET` | `/api/research/projects/{id}` | Get project details | ✅ |
| `POST` | `/api/research/projects/{id}/execute` | Execute research | ✅ |

### Tools

| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| `GET` | `/api/tools` | List available tools | ✅ |
| `POST` | `/api/tools/execute` | Execute a tool | ✅ |

### WebSocket

| Protocol | Endpoint | Description | Auth |
|----------|----------|-------------|------|
| `WS` | `/ws/{session_id}` | Real-time streaming | Optional¹ |

> ¹ Authentication is bypassed in dev mode (`DEV_MODE=true`). In production, pass a JWT token as a query parameter.

### System

| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| `GET` | `/` | Root (app info) | ❌ |
| `GET` | `/api/health` | Health check | ❌ |

---

## 🔧 Configuration

### Backend (`backend/.env`)

| Variable | Required | Description | Default |
|----------|----------|-------------|---------|
| `DATABASE_URL` | ✅ | PostgreSQL async connection string | `postgresql+asyncpg://jarvis:jarvis@localhost:5432/jarvis` |
| `DATABASE_URL_SYNC` | ✅ | PostgreSQL sync connection string | `postgresql+psycopg2://jarvis:jarvis@localhost:5432/jarvis` |
| `GROQ_API_KEY` | ✅ | Groq API key ([get one free](https://console.groq.com)) | — |
| `OPENAI_API_KEY` | ❌ | OpenAI API key (optional fallback) | — |
| `JWT_SECRET_KEY` | ✅ | Secret for signing JWT tokens | `change-me-in-production` |
| `EMBEDDING_MODEL` | ❌ | Sentence transformer model | `all-MiniLM-L6-v2` |
| `DEBUG` | ❌ | Enable debug mode | `true` |
| `HOST` | ❌ | Backend bind address | `0.0.0.0` |
| `PORT` | ❌ | Backend port | `8000` |
| `LOG_LEVEL` | ❌ | Logging level | `INFO` |

### Extension (`browser-extension/.env`)

| Variable | Required | Description | Default |
|----------|----------|-------------|---------|
| `PLASMO_PUBLIC_API_URL` | ✅ | Backend API base URL | `http://localhost:8000` |
| `PLASMO_PUBLIC_WS_URL` | ✅ | WebSocket URL | `ws://localhost:8000/ws` |

---

## 🐳 Docker Commands

```bash
# Start only PostgreSQL (recommended for development)
docker compose up -d postgres

# Start everything (backend + PostgreSQL)
docker compose up -d

# View PostgreSQL logs
docker compose logs -f postgres

# View backend logs
docker compose logs -f backend

# Stop all services
docker compose down

# Stop and delete volumes (wipes database)
docker compose down -v

# Reset database (full wipe + restart)
docker compose down -v && docker compose up -d postgres
```

---

## 🧪 Development

```bash
# Backend: type checking (future)
# cd backend && mypy app/

# Extension: type checking
cd browser-extension
npm run typecheck

# Extension: production build
npm run build

# Extension: package for Chrome Web Store
npm run package

# Automated setup (creates env files, installs deps, starts Docker)
bash setup.sh
```

---

## 🚨 Troubleshooting

| Problem | Solution |
|---------|----------|
| **Port 8000 already in use** | `netstat -ano \| findstr :8000` then `taskkill /PID <PID> /F` (Windows) or `lsof -i :8000` then `kill -9 <PID>` (macOS/Linux) |
| **Port 5432 already in use** | Another PostgreSQL instance is running. Stop it or change the Docker port mapping in `docker-compose.yml` |
| **Database connection refused** | Ensure Docker is running: `docker ps`. Verify the PostgreSQL container is healthy |
| **"No module named 'app'"** | Run uvicorn from the `backend/` directory, not the project root |
| **CORS errors in extension** | The backend allows `chrome-extension://*` origins. Check the extension ID in the CORS regex if you see persistent errors |
| **Extension not loading** | Ensure `npm run dev` completed successfully and `build/chrome-mv3-dev/manifest.json` exists |
| **Blank popup** | Check Chrome DevTools console for errors. Re-run `npm run dev` and reload the extension |
| **"Could not establish connection"** | Reload the extension at `chrome://extensions/` → click refresh on Jarvis |
| **401 Unauthorized on summary** | Register/login first. The `/summarize/stream` endpoint requires authentication |
| **Summary not auto-triggering** | Ensure you're on a page with readable content. Try refreshing the page |
| **Docker compose command not found** | Use `docker-compose` (with hyphen) for older Docker installations |

---

## 🛠 Tech Stack

| Layer | Technology |
|-------|------------|
| **Frontend** | React 18, TypeScript, Plasmo, TailwindCSS, Framer Motion |
| **Backend** | Python 3.10+, FastAPI, Uvicorn, LangGraph |
| **Database** | PostgreSQL 16 + pgvector |
| **AI/LLM** | Groq (primary), OpenAI (fallback), LangChain |
| **Auth** | JWT (python-jose), bcrypt (passlib) |
| **Real-Time** | WebSockets, Server-Sent Events (SSE) |
| **Vector Search** | pgvector, sentence-transformers (all-MiniLM-L6-v2) |
| **Containerization** | Docker, Docker Compose |

---

## 📄 License

**MIT License** — see the [LICENSE](LICENSE) file for details.

---

<div align="center">
  <br/>
  <p><em>Built with ❤️ using React, FastAPI, PostgreSQL (pgvector), LangGraph, and Groq AI</em></p>
  <br/>
</div>
