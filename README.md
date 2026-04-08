# MindBot — Intelligent Conversational AI Assistant

A production-ready multi-modal AI chatbot with RAG, voice, vision, and agent capabilities.

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Python 3.11, FastAPI, LangChain |
| Vector DB | FAISS |
| LLM | OpenAI GPT-4o / GPT-4 Vision |
| Speech | OpenAI Whisper |
| Frontend | React.js, Vite |
| Deployment | Docker + Docker Compose |

---

## Project Structure

```
mindbot/
├── backend/
│   ├── main.py                  # FastAPI app entry point
│   ├── config.py                # Settings & env vars
│   ├── routers/
│   │   ├── chat.py              # Chat & streaming endpoints
│   │   ├── rag.py               # Document ingestion & retrieval
│   │   ├── voice.py             # Whisper speech-to-text
│   │   ├── vision.py            # GPT-4 Vision image analysis
│   │   └── agent.py             # Autonomous agent endpoints
│   ├── services/
│   │   ├── rag_service.py       # FAISS + LangChain RAG pipeline
│   │   ├── agent_service.py     # LangChain agent with tools
│   │   ├── memory_service.py    # Conversation memory management
│   │   ├── whisper_service.py   # Audio transcription
│   │   ├── vision_service.py    # Image understanding
│   │   └── safety_service.py   # Content moderation & evaluation
│   └── utils/
│       ├── chunker.py           # Document chunking strategies
│       └── embeddings.py        # Embedding utilities
├── frontend/
│   ├── src/
│   │   ├── App.jsx              # Root component
│   │   ├── components/
│   │   │   ├── ChatWindow.jsx   # Main chat UI
│   │   │   ├── MessageBubble.jsx
│   │   │   ├── InputBar.jsx     # Text + voice + file input
│   │   │   ├── Sidebar.jsx      # History & settings
│   │   │   └── DocumentPanel.jsx# RAG document manager
│   │   ├── hooks/
│   │   │   ├── useChat.js       # Chat state & streaming
│   │   │   └── useVoice.js      # Voice recording hook
│   │   └── utils/
│   │       └── api.js           # API client
│   ├── package.json
│   └── vite.config.js
├── docker-compose.yml
├── requirements.txt
└── .env.example
```

---

## Quick Start

### 1. Clone & configure

```bash
git clone <repo>
cd mindbot
cp .env.example .env
# Edit .env and add your API keys
```

### 2. Run with Docker (recommended)

```bash
docker-compose up --build
```

- Backend API: http://localhost:8000
- Frontend: http://localhost:5173
- API Docs: http://localhost:8000/docs

### 3. Run manually

**Backend:**
```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

**Frontend:**
```bash
cd frontend
npm install
npm run dev
```

---

## Environment Variables

```env
OPENAI_API_KEY=sk-...
OPENAI_MODEL=gpt-4o
OPENAI_VISION_MODEL=gpt-4o
WHISPER_MODEL=whisper-1
SERPAPI_KEY=...          # For web search agent tool
FAISS_INDEX_PATH=./data/faiss_index
MAX_TOKENS=2000
TEMPERATURE=0.7
CORS_ORIGINS=http://localhost:5173
```

---

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/chat/stream` | Streaming chat with memory |
| POST | `/rag/ingest` | Upload & index documents |
| POST | `/rag/query` | RAG-powered Q&A |
| POST | `/voice/transcribe` | Whisper transcription |
| POST | `/vision/analyze` | GPT-4 Vision image analysis |
| POST | `/agent/run` | Run autonomous agent |
| GET | `/chat/history/{session_id}` | Get conversation history |
| DELETE | `/chat/history/{session_id}` | Clear conversation |
