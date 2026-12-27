# Queflow v2.0 + Kiuee AI Architecture

## Package Layout

```text
Queflow-app/
├── app.py                          # Main Streamlit entrypoint (backward-compatible API)
├── quaeflow.py                     # Streamlit launcher alias
├── kiuee.py                        # Standalone "Hey Kiuee" Desktop Voice & Reminder Assistant
├── code.py                         # Interactive terminal CLI with Kiuee AI integration
├── queflow/
│   ├── config.py                   # Environment & runtime configuration
│   ├── models.py                   # TaskItem, NotificationRecord, AgentDecision dataclasses
│   ├── db.py                       # Thread-safe SQLite repository & schema migrations
│   ├── agent/
│   │   ├── time_parser.py          # English + Banglish natural datetime parser
│   │   ├── nlu.py                  # Zero-latency deterministic intent & entity engine
│   │   ├── llm_client.py           # Local Ollama + Gemini + OpenAI structured JSON client
│   │   └── orchestrator.py         # KiueeAgent command router & SQLite tool executor
│   ├── voice/
│   │   ├── wake_word.py            # "Hey Kiuee" phonetic + fuzzy wake-word detector
│   │   ├── tts.py                  # Non-blocking macOS `say` / pyttsx3 / Linux TTS speaker
│   │   ├── stt.py                  # Desktop microphone SpeechRecognition loop
│   │   └── browser_widget.py       # Embedded HTML5 Web Speech API Voice Orb for Streamlit
│   ├── notifications/
│   │   ├── notifier.py             # Native macOS osascript / Linux notify-send / plyer alerts
│   │   └── scheduler.py            # Background ReminderDaemon for pending & due-soon tasks
│   ├── desktop/
│   │   └── assistant.py            # Desktop daemon, REPL shell, and Tkinter floating HUD
│   └── ui/
│       ├── styles.py               # Sora glassmorphic dark dashboard CSS
│       └── dashboard.py            # Full Streamlit dashboard UI & control center
└── tests/                          # Pytest unit & integration test suite
```
