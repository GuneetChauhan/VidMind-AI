# 🎙️ VidMind AI — AI Video Assistant

> Paste any YouTube link. Get a full transcript, executive summary, action items, key decisions, open questions — and chat with the video using AI.

![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=flat&logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-1.35+-FF4B4B?style=flat&logo=streamlit&logoColor=white)
![LangChain](https://img.shields.io/badge/LangChain-0.2+-1C3C3C?style=flat)
![Groq](https://img.shields.io/badge/Groq-API-F55036?style=flat)
![Whisper](https://img.shields.io/badge/OpenAI-Whisper-412991?style=flat&logo=openai&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green?style=flat)

---

## 🚀 What it does

VidMind AI runs any YouTube video or local audio/video file through a full AI pipeline:

1. **Downloads** audio via `yt-dlp` (with optional cookie auth for private/age-gated videos)
2. **Transcribes** speech using OpenAI Whisper — local, offline, no API cost
3. **Summarizes** the content using `openai/gpt-oss-120b` via Groq
4. **Extracts** action items, key decisions, and open questions
5. **Builds a RAG system** over the transcript (ChromaDB + HuggingFace embeddings)
6. **Chat interface** — ask anything about the video content

Supports both **English** (Whisper) and **Hinglish** (Sarvam AI STT, translates to English).

---

## 🖥️ UI Preview

| Section | Description |
|---------|-------------|
| **Hero** | Dark purple theme, gradient title, YouTube URL input |
| **Pipeline** | Live status updates as each step runs |
| **Insights tab** | Summary, Action Items, Key Decisions, Open Questions — side by side |
| **Chat tab** | Full RAG-powered Q&A chat with the video |
| **Transcript tab** | Full collapsible transcript |

Built with a custom Streamlit UI — `Syne` display font, glassmorphism cards, animated hover effects.

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|------------|
| Audio Download | `yt-dlp` |
| Audio Processing | `pydub` + `ffmpeg` |
| Transcription (English) | OpenAI `Whisper` — local, runs on CPU |
| Transcription (Hinglish) | Sarvam AI `saaras:v2.5` — translates to English |
| LLM | `openai/gpt-oss-120b` via Groq API |
| Orchestration | `LangChain` LCEL chains |
| Embeddings | `HuggingFace` — `all-MiniLM-L6-v2` |
| Vector Store | `ChromaDB` (local, persisted) |
| UI | `Streamlit` |

---

## 📁 Project Structure

```
ai-video-assistant/
├── app.py                   # Streamlit UI — main entry point
├── main.py                  # CLI entry point
├── refresh_cookies.py       # Chrome cookie export helper (see notes below)
├── core/
│   ├── transcriber.py       # Whisper (English) + Sarvam AI (Hinglish)
│   ├── summarizer.py        # LangChain map-reduce summarization
│   ├── extractor.py         # Action items, decisions, open questions
│   ├── rag_engine.py        # RAG chain + conversational Q&A
│   └── vector_store.py      # ChromaDB vector store builder
├── utils/
│   └── audio_processor.py   # yt-dlp download + pydub chunking
├── cookies/                 # YouTube cookies (gitignored — never committed)
├── downloads/               # Downloaded audio files (gitignored)
├── vector_db/               # ChromaDB persistence (gitignored)
├── .env.example             # Template for environment variables
├── requirements.txt
└── .env                     # Your API keys (gitignored — never committed)
```

---

## ⚡ Quickstart

### 1. Clone the repo
```bash
git clone https://github.com/Jatin2011-ui/AI-video-copy_genAI.git
cd AI-video-copy_genAI
```

### 2. Create virtual environment
```bash
python -m venv .venv

# Windows
.venv\Scripts\activate

# Mac / Linux
source .venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Set up environment variables
```bash
# Copy the template and fill in your real keys
copy .env.example .env     # Windows
cp .env.example .env       # Mac/Linux
```

Edit `.env`:
```env
GROQ_API_KEY=your_groq_api_key
SARVAM_API_KEY=your_sarvam_api_key   # optional — only for Hinglish
WHISPER_MODEL=small                   # tiny | base | small | medium
COOKIE_FILE_PATH=cookies/youtube_cookies.txt
DOWNLOAD_DIR=downloads
```

Get your keys:
- **Groq** → [console.groq.com/keys](https://console.groq.com/keys)
- **Sarvam** → [dashboard.sarvam.ai](https://dashboard.sarvam.ai) *(Hinglish only)*

### 5. Install FFmpeg
FFmpeg is required for audio extraction.

```bash
# Windows
winget install ffmpeg

# Mac
brew install ffmpeg

# Ubuntu / Debian
sudo apt install ffmpeg
```

### 6. Set up YouTube cookies *(optional — for private/age-gated videos)*

Chrome 127+ uses App-Bound Encryption (v20) which prevents external cookie extraction.
Use the browser extension method instead:

1. Install **[Get cookies.txt LOCALLY](https://chromewebstore.google.com/detail/get-cookiestxt-locally/cclelndahbckbenkjhflpdbgdldlbecc)** from the Chrome Web Store
2. Go to **[youtube.com](https://youtube.com)** while logged in to your Google account
3. Click the extension icon → **Export** → save the file as `cookies/youtube_cookies.txt`

> **Note:** Public YouTube videos work without cookies. You only need this for age-gated, members-only, or login-required videos. Cookies expire after a few weeks — re-export when needed.

### 7. Run the app
```bash
streamlit run app.py
```

Open [http://localhost:8501](http://localhost:8501) in your browser.

---

## 🖥️ CLI Usage

Prefer the terminal? Use the CLI entry point:

```bash
python main.py
```

```
Enter YouTube video URL or local file path: https://youtube.com/watch?v=...
Language (English/Hinglish): English
```

---

## 🔧 Configuration

| Variable | Default | Description |
|----------|---------|-------------|
| `GROQ_API_KEY` | — | **Required.** Get from [console.groq.com](https://console.groq.com) |
| `SARVAM_API_KEY` | — | Optional. Required only for Hinglish mode |
| `WHISPER_MODEL` | `small` | Whisper model size: `tiny` / `base` / `small` / `medium` |
| `SARVAM_STT_MODEL` | `saaras:v2.5` | Sarvam speech-to-text model |
| `COOKIE_FILE_PATH` | `cookies/youtube_cookies.txt` | Path to exported YouTube session cookies |
| `DOWNLOAD_DIR` | `downloads` | Directory where audio files are saved |
| `MAX_RETRIES` | `3` | API retry attempts |

**Whisper model tradeoff:**

| Model | Speed | Accuracy | VRAM |
|-------|-------|----------|------|
| `tiny` | Fastest | Basic | ~1 GB |
| `base` | Fast | Good | ~1 GB |
| `small` | Balanced ✅ | Very good | ~2 GB |
| `medium` | Slow | Best | ~5 GB |

---

## 🔒 Security Notes

- `.env` — gitignored, **never committed**
- `cookies/youtube_cookies.txt` — gitignored, **never committed** (contains session tokens)
- `downloads/` and `vector_db/` — gitignored (runtime data)
- All sensitive values loaded via `python-dotenv` at runtime

---

## 📦 Dependencies

```
# Core pipeline
yt-dlp                 # YouTube audio download
pydub                  # Audio processing & chunking
openai-whisper         # Local speech-to-text
torch / torchaudio     # Whisper backend

# LLM & RAG
langchain              # LCEL chain orchestration
langchain-groq         # Groq API integration
langchain-core
langchain-community
langchain-text-splitters
langchain-huggingface  # HuggingFace embeddings
langchain-chroma       # ChromaDB integration
chromadb               # Local vector store
sentence-transformers  # all-MiniLM-L6-v2 embeddings

# UI
streamlit

# Utilities
python-dotenv
requests
pycryptodome           # AES decryption (cookie helper)
numpy
tqdm
```

---

## 🗺️ Roadmap

- [ ] Export summary as PDF / DOCX
- [ ] Speaker diarization (who said what)
- [ ] Multi-video batch processing
- [ ] Streamlit Cloud deployment support
- [ ] Support for local MP4 / MP3 file upload via UI

---

## 👨‍💻 Author

**Jatin Prabhakar**  
B.Tech CSE — Batch 2027 | Bharati Vidyapeeth's College of Engineering, New Delhi

[![GitHub](https://img.shields.io/badge/GitHub-Jatin2011--ui-181717?style=flat&logo=github)](https://github.com/Jatin2011-ui)
