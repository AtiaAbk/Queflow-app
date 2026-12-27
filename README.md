<div align="center">

# ⚡ Queflow AI — Deadline-Aware Task Manager & `"Hey Kiuee"` Desktop Assistant

> **A lightweight, deadline-aware productivity & task scheduling platform built with Python, Streamlit, and SQLite — now supercharged with `Kiuee`, a voice-activated (`"Hey Kiuee"`) & text-driven AI Desktop Assistant featuring proactive OS notifications and spoken deadline reminders.**

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.30%2B-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)](https://streamlit.io/)
[![SQLite](https://img.shields.io/badge/SQLite-Embedded-003B57?style=for-the-badge&logo=sqlite&logoColor=white)](https://www.sqlite.org/)
[![Ollama](https://img.shields.io/badge/AI_Agent-Hey_Kiuee_(Ollama_%2B_NLU)-10B981?style=for-the-badge)](docs/KIUEE_VOICE_GUIDE.md)
[![Portfolio](https://img.shields.io/badge/Portfolio-atiaoishi.pages.dev-6366F1?style=for-the-badge)](https://atiaoishi.pages.dev/)
[![License](https://img.shields.io/badge/License-MIT-22C55E?style=for-the-badge)](LICENSE)

<br />

<img src="assets/portfolio/how-it-works.jpg" alt="Queflow — How It Works & Live Dashboard Overview (from atiaoishi.pages.dev)" width="100%" />

*Featured on [atiaoishi.pages.dev](https://atiaoishi.pages.dev/) — Queflow's real-time deadline state machine, now upgraded with the **Kiuee** Voice & Desktop AI Agent.*

</div>

---

## ✨ What's New in Queflow AI v2.0 (`Kiuee` Edition)

- 🎙️ **`"Hey Kiuee"` Voice Wake-Word Assistant**: Call **"Hey Kiuee"** in either the embedded Streamlit Web Speech Voice Orb or the standalone desktop daemon (`python kiuee.py`) to wake your personal task assistant hands-free.
- 💬 **Voice & Text Task Commands (English + Banglish)**: Add, complete (`mark done`), snooze, reschedule, remove/delete single tasks, or bulk-clean expired/completed tasks naturally by speaking or typing.
- 🧠 **Hybrid Local LLM + Zero-Latency Smart NLU**: Auto-connects to local **Ollama** (e.g., `qwen3.5:2b` / `llama3.2`), optional **Google Gemini** or **OpenAI** APIs, and includes an offline deterministic English + Banglish NLU engine so commands work instantaneously even offline.
- 🔔 **Proactive Desktop Notifications & Spoken Reminders**: Background `ReminderDaemon` monitors `tasks.db` continuously and dispatches native OS notifications (macOS Notification Center, Linux `notify-send`, Windows Toast) + spoken TTS alerts for:
  - **Upcoming Deadlines** (configurable lead window, default `15 min` before)
  - **Urgent Final Calls** (`2 min` before due time)
  - **Newly Expired Deadlines**
  - **Periodic Pending-Task Digests** whenever tasks are waiting in your queue
- 🖥️ **3 Ways to Run**:
  1. **Streamlit AI Web Dashboard** (`streamlit run app.py` / `streamlit run quaeflow.py`)
  2. **Standalone Desktop Voice Daemon & Floating Always-on-Top HUD** (`python kiuee.py` / `python kiuee.py --hud`)
  3. **Interactive Terminal CLI** (`python code.py`)

---

## 🖼️ Visual Showcase & Architecture

### Kiuee AI + Queflow v2.0 Pipeline

<p align="center">
  <img src="assets/portfolio/kiuee-ai-architecture.svg" alt="Queflow v2.0 + Hey Kiuee AI Architecture" width="100%" />
</p>

### Core Dashboard & Analytics Previews *(from [atiaoishi.pages.dev](https://atiaoishi.pages.dev/))*

| Live Task Scheduling Dashboard | Status KPIs & Pandas Analytics |
| :---: | :---: |
| <img src="assets/portfolio/task-dashboard.jpg" alt="Queflow Task Scheduling UI" width="100%" /> | <img src="assets/portfolio/analytics-overview.jpg" alt="Queflow Overview Metrics & Analytics" width="100%" /> |

<details>
<summary><b>📐 View Core Streamlit + SQLite Architecture Blueprint</b></summary>
<br />
<p align="center">
  <img src="assets/portfolio/architecture-blueprint.svg" alt="Queflow Core SQLite & Streamlit Blueprint" width="100%" />
</p>
</details>

---

## 🗣️ Talking to Kiuee (`"Hey Kiuee"`)

Kiuee understands natural **English** and **Banglish** commands across voice and text:

| Action | Example Voice / Text Command |
| :--- | :--- |
| **Wake Assistant** | `"Hey Kiuee"` |
| **Add Task** | `"Hey Kiuee, add submit lab report tomorrow at 5pm high priority"` |
| **Add (Banglish)** | `"Hey Kiuee, assignment ajke rat 9 tay add koro"` |
| **Mark Done** | `"Hey Kiuee, mark lab report as done"` / `"assignment done koro"` |
| **Delete / Remove** | `"Hey Kiuee, delete homework"` / `"remove task #3"` / `"note delete koro"` |
| **Bulk Cleanup** | `"Hey Kiuee, clear all expired tasks"` / `"clear completed tasks"` |
| **Snooze / Move** | `"Hey Kiuee, snooze project presentation by 20 minutes"` |
| **Pending Check** | `"Hey Kiuee, what tasks are pending?"` / `"koyta task baki ache?"` |
| **Daily Briefing** | `"Hey Kiuee, give me my daily briefing"` |

> 📖 See the full command reference in [`docs/KIUEE_VOICE_GUIDE.md`](docs/KIUEE_VOICE_GUIDE.md).

---

## 🛠️ Tech Stack

| Layer | Technology |
| :--- | :--- |
| **Web Dashboard** | Streamlit + Custom `Sora` Glassmorphic UI + Embedded Web Speech Voice Orb |
| **AI Brain (`Kiuee`)** | Hybrid Local Ollama (`qwen3.5:2b`) / Gemini / OpenAI + Deterministic English/Banglish NLU |
| **Voice I/O** | Web Speech API (`SpeechRecognition` & `speechSynthesis`), Python `SpeechRecognition`, macOS `say` / `pyttsx3` |
| **Notifications** | Background `ReminderDaemon` + macOS `osascript` / Linux `notify-send` / Cross-platform Toast + Spoken Alerts |
| **Database** | Embedded SQLite3 (`tasks.db`) with automatic zero-downtime v2 schema migration |
| **Analytics & Tests** | Pandas DataFrames, CSV Export, `pytest` Automated Test Suite |

---

## 🚀 Getting Started

### 1. Clone the Repository

```bash
git clone https://github.com/AtiaAbk/Queflow-app.git
cd Queflow-app
```

### 2. Set Up Virtual Environment & Install Dependencies

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 3. Run the AI-Integrated Streamlit Dashboard

```bash
streamlit run app.py
# or
streamlit run quaeflow.py
```

Open `http://localhost:8501` in Chrome/Edge/Safari, click **`👂 Wake: "Hey Kiuee"`** on the Voice Orb (or type in the Kiuee command bar), and start managing tasks hands-free!

### 4. Run Kiuee as a Standalone Desktop Assistant

```bash
# Interactive Desktop Voice + Text + Background OS Notification Daemon
python kiuee.py

# Floating Always-on-Top Desktop Assistant HUD Window
python kiuee.py --hud

# Execute a one-shot voice/text command from anywhere
python kiuee.py --once "Hey Kiuee, what tasks are pending?"

# Trigger an immediate pending-task desktop notification scan
python kiuee.py --check-reminders
```

### 5. Run Tests

```bash
pytest -v
```

---

## 📂 Project Structure

```text
Queflow-app/
├── app.py                          # Main Streamlit AI Dashboard entrypoint
├── quaeflow.py                     # Streamlit launcher alias
├── kiuee.py                        # Standalone "Hey Kiuee" Desktop Assistant & HUD
├── code.py                         # Interactive terminal CLI with Kiuee AI support
├── tasks.db                        # Embedded SQLite database (auto-migrated)
├── requirements.txt                # Python dependencies
├── .env.example                    # Optional LLM, Voice & Reminder configuration
├── assets/portfolio/               # Official project screenshots & architecture SVGs
├── docs/                           # Voice command guide & system architecture docs
├── queflow/                        # Core modular Python package
│   ├── agent/                      # NLU, Banglish/English time parser, Ollama/LLM client
│   ├── voice/                      # "Hey Kiuee" wake-word detector, TTS, STT, Browser Orb
│   ├── notifications/              # OS desktop notifier & background ReminderDaemon
│   ├── desktop/                    # Desktop assistant loop & floating Tkinter HUD
│   └── ui/                         # Streamlit styles & interactive dashboard
└── tests/                          # Automated pytest unit & integration tests
```

---

## 🗺️ Roadmap

- [x] Real-time Pending / Done / Expired automatic status evaluation
- [x] Task categories (`#study`, `#work`, `#personal`, `#health`, `#finance`) & priority levels
- [x] `"Hey Kiuee"` voice wake-word & natural English/Banglish AI agent
- [x] Proactive desktop notifications & spoken deadline reminders
- [x] CSV export & expanded category/priority analytics
- [ ] Optional cloud calendar sync (Google Calendar / iCal)

---

## 📄 License

This project is licensed under the [MIT License](LICENSE).

---

## 👩‍💻 Author

**Atia Sanjida (Oishi)**  
- 🌐 Portfolio: [atiaoishi.pages.dev](https://atiaoishi.pages.dev/)
- 💻 GitHub: [@AtiaAbk](https://github.com/AtiaAbk)
- 🔗 LinkedIn: [linkedin.com/in/atia-oishe-085947233](https://www.linkedin.com/in/atia-oishe-085947233/)
- 📧 Email: [atia.abk@gmail.com](mailto:atia.abk@gmail.com)
