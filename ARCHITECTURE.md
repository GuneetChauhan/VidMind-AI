# 🗺️ VidMind AI — Architecture & Workflow

## How it works (Simple View)

```
User pastes YouTube URL
        │
        ▼
┌─────────────────┐
│   yt-dlp        │  Downloads audio from YouTube
│  (+ cookies)    │  (uses cookies for private videos)
└────────┬────────┘
         │  .wav file
         ▼
┌─────────────────┐
│   pydub         │  Splits audio into 10-min chunks
└────────┬────────┘
         │  chunk_1.wav, chunk_2.wav ...
         ▼
┌─────────────────────────────────┐
│         Transcription           │
│                                 │
│  English  →  OpenAI Whisper     │  Runs locally on CPU
│  Hinglish →  Sarvam AI API      │  Translates to English
└────────┬────────────────────────┘
         │  full transcript (text)
         ▼
┌──────────────────────────────────────────────────────┐
│                  Groq LLM  (openai/gpt-oss-120b)     │
│                                                      │
│  ┌─────────────┐  ┌──────────────┐  ┌────────────┐  │
│  │  Summarizer │  │  Extractor   │  │ RAG Engine │  │
│  │             │  │              │  │            │  │
│  │ map-reduce  │  │ action items │  │ ChromaDB   │  │
│  │ summary     │  │ decisions    │  │ embeddings │  │
│  │             │  │ questions    │  │ Q&A chat   │  │
│  └─────────────┘  └──────────────┘  └────────────┘  │
└──────────────────────┬───────────────────────────────┘
                       │
                       ▼
              ┌────────────────┐
              │  Streamlit UI  │
              │                │
              │  📋 Insights   │  Summary, actions, decisions
              │  💬 Chat       │  Ask anything about the video
              │  📄 Transcript │  Full text
              └────────────────┘
```

---

## Step-by-Step Pipeline

| Step | Module | What happens |
|------|--------|-------------|
| 1 | `utils/audio_processor.py` | Download YouTube audio as `.wav` using yt-dlp |
| 2 | `utils/audio_processor.py` | Split audio into 10-minute chunks using pydub |
| 3 | `core/transcriber.py` | Transcribe each chunk — Whisper (English) or Sarvam AI (Hinglish) |
| 4 | `core/summarizer.py` | Summarize transcript in chunks, then combine into one final summary |
| 5 | `core/extractor.py` | Extract action items, key decisions, and open questions |
| 6 | `core/vector_store.py` | Embed transcript into ChromaDB vector store |
| 7 | `core/rag_engine.py` | Build RAG chain — user can now chat with the video |
| 8 | `app.py` | Display everything in the Streamlit UI |

---

## Component Map

```
ai-video-assistant/
│
├── app.py                ← Streamlit UI (entry point)
│
├── core/
│   ├── transcriber.py    ← Speech → Text
│   ├── summarizer.py     ← Text → Summary (LLM)
│   ├── extractor.py      ← Text → Action Items / Decisions / Questions (LLM)
│   ├── rag_engine.py     ← Text → Searchable Q&A (LLM + Vector DB)
│   └── vector_store.py   ← Builds & loads ChromaDB
│
├── utils/
│   └── audio_processor.py ← YouTube URL → .wav chunks
│
├── cookies/
│   └── youtube_cookies.txt ← Auth cookies for yt-dlp (gitignored)
│
├── downloads/             ← Audio files (gitignored)
└── vector_db/             ← ChromaDB data (gitignored)
```

---

## Data Flow (One Line)

```
YouTube URL → WAV → Chunks → Transcript → Summary + Insights + RAG → UI
```

---

## Key APIs & Models

| Purpose | Tool | Runs Where |
|---------|------|------------|
| YouTube download | `yt-dlp` | Local |
| Audio splitting | `pydub` + FFmpeg | Local |
| English transcription | `OpenAI Whisper (small)` | Local (CPU) |
| Hinglish transcription | `Sarvam AI saaras:v2.5` | Cloud API |
| Summarization & Insights | `openai/gpt-oss-120b` via Groq | Cloud API |
| Embeddings | `all-MiniLM-L6-v2` (HuggingFace) | Local (CPU) |
| Vector search | `ChromaDB` | Local |
| UI | `Streamlit` | Local |
