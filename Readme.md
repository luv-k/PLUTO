# PLUTO — Personal Local Unified Task Operator

> A private, local AI assistant that lives in your system tray. Talks back. Sees your screen. Remembers you.

![PLUTO Banner](assets/pluto_banner.png)

---

## What is PLUTO?

PLUTO is a fully local, privacy-first AI assistant built for Windows. It runs entirely on your machine — no cloud, no subscriptions, no data leaving your device. It greets you every morning, reminds you of your tasks, opens your workspace, and stays out of your way until you need it.

Think Jarvis, but yours.

---

## Preview

> _Screenshots coming soon — run PLUTO and add yours here!_

| Chat Window | Voice Input | Screen Analysis |
|---|---|---|
| ![chat](assets/screenshots/chat.png) | ![voice](assets/screenshots/voice.png) | ![screen](assets/screenshots/screen.png) |

---

## Features

- **Conversational AI** — natural, context-aware chat powered by local LLMs via Ollama
- **Voice in + out** — speak to PLUTO and hear it respond using Whisper + Edge TTS
- **Screen vision** — analyze your screen, a specific window, or your webcam feed
- **Persistent memory** — remembers past sessions using ChromaDB vector search
- **Web search** — `/search` pulls live results via DuckDuckGo
- **Task manager** — add, list, complete and delete tasks with deadlines
- **Shell runner** — run terminal commands directly from chat
- **File reader** — read and summarize `.txt`, `.md`, `.pdf` files
- **Personal facts** — save and recall things about yourself
- **Startup briefing** — greets you on launch with date, weather and pending tasks
- **System tray** — runs silently in the background, always ready
- **100% local** — no API keys, no internet required (except web search)

---

## Tech Stack

| Layer | Technology |
|---|---|
| UI | PyQt6 |
| System tray | pystray |
| LLM | Ollama (llama3.2) |
| Vision | LLaVA-phi3 via Ollama |
| Voice input | Whisper (local) |
| Voice output | Edge TTS + PowerShell |
| Memory (short) | In-memory session store |
| Memory (long) | ChromaDB + SQLite |
| Screen capture | Win32 API (pywin32) |
| Web search | DuckDuckGo Search |
| File reading | PyPDF2 |

---

## Requirements

- Windows 10 or 11
- Python 3.11+
- [Ollama](https://ollama.com) installed and running

---

## Installation

**1. Clone the repo**
```bash
git clone https://github.com/yourusername/pluto.git
cd pluto
```

**2. Create a virtual environment**
```bash
python -m venv .venv
.venv\Scripts\activate
```

**3. Install dependencies**
```bash
pip install -r requirements.txt
```

**4. Install Ollama and pull models**
```bash
# install from https://ollama.com then run:
ollama pull llama3.2
ollama pull llava-phi3
```

**5. Run PLUTO**
```bash
python main.py
```

PLUTO will appear in your system tray and the chat window will open automatically.

---

## requirements.txt

```
PyQt6
pystray
pillow
langchain
langchain-openai
langchain-core
sqlalchemy
chromadb
edge-tts
openai-whisper
sounddevice
soundfile
numpy
opencv-python
pywin32
requests
duckduckgo-search
PyPDF2
```

---

## Slash Commands

### General
| Command | Description |
|---|---|
| `/help` | Show all commands |
| `/voice true\|false` | Toggle voice responses on or off |
| `/startup enable\|disable` | Toggle Windows boot startup |

### Vision
| Command | Description |
|---|---|
| `/screen [--show] [--save] [prompt]` | Analyze your screen |
| `/cam [--show] [--save] [prompt]` | Analyze webcam feed |
| `/window <name> [--show] [--save] [prompt]` | Analyze a specific window |

### Memory
| Command | Description |
|---|---|
| `/endsession` | Summarize and save current session |
| `/sessions` | View past session summaries |
| `/history` | Show current session messages |
| `/clear` | Wipe all memory |

### Tools
| Command | Description |
|---|---|
| `/search <query>` | Search the web |
| `/run <command>` | Run a shell command |
| `/file <path> [question]` | Read and summarize a file |
| `/remember <fact>` | Save a personal fact |
| `/recall [query]` | Retrieve saved facts |

### Tasks
| Command | Description |
|---|---|
| `/task add <title> [--due <date>]` | Add a task |
| `/task list` | Show pending tasks |
| `/task list --all` | Show all tasks including done |
| `/task done <id>` | Mark a task complete |
| `/task delete <id>` | Delete a task |

---

## Project Structure

```
PLUTO/
├── main.py                 # entry point
├── core/
│   ├── brain.py            # LLM logic + slash command router
│   ├── memory.py           # SQLite session summaries
│   ├── session.py          # in-memory current session
│   ├── chroma_memory.py    # ChromaDB vector memory
│   ├── vision.py           # screen + webcam capture
│   ├── voice.py            # Whisper STT + Edge TTS
│   ├── tools.py            # search, shell, file, facts
│   ├── tasks.py            # task manager
│   ├── startup.py          # morning briefing
│   ├── autostart.py        # Windows registry autostart
│   └── health.py           # Ollama health check
├── ui/
│   ├── chat_window.py      # PyQt6 chat UI
│   └── tray.py             # system tray icon
└── assets/
    └── pluto.ico           # app icon
```

---

## Customizing Startup Apps

Edit `STARTUP_APPS` in `core/startup.py` to open apps automatically when PLUTO launches:

```python
STARTUP_APPS = [
    "code",       # VS Code
    "chrome",     # Chrome
]
```

---

## Roadmap

- [ ] Wake word detection (Hey PLUTO)
- [ ] Windows installer (Inno Setup)
- [ ] Multi-model switching via `/model`
- [ ] Plugin system for custom tools
- [ ] Mobile companion app

---

## License

This is a personal project. Feel free to fork and build your own version.

---

> Built with Python, Ollama, and too many late nights. 🚀