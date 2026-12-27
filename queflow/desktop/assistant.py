"""Kiuee Desktop Assistant runtime: wake-word voice loop, interactive shell, and reminder daemon."""

from __future__ import annotations

import sys
import threading
import time
from typing import Optional

from queflow.agent.orchestrator import KiueeAgent
from queflow.config import KiueeConfig, load_config
from queflow.db import TaskRepository
from queflow.notifications.notifier import DesktopNotifier
from queflow.notifications.scheduler import ReminderDaemon
from queflow.voice.stt import DesktopVoiceListener
from queflow.voice.tts import VoiceSpeaker
from queflow.voice.wake_word import strip_wake_word


BANNER = r"""
╔══════════════════════════════════════════════════════════════════╗
║  ⚡ QUEFLOW AI  •  KIUEE DESKTOP & VOICE ASSISTANT v2.0          ║
║  Wake Phrase : "Hey Kiuee"                                       ║
║  Capabilities: Add • Done • Delete • Snooze • Pending Reminders  ║
╚══════════════════════════════════════════════════════════════════╝
"""


class KiueeDesktopAssistant:
    """Runs Kiuee on the user's desktop with voice wake-word detection, text shell, and OS alerts."""

    def __init__(self, config: Optional[KiueeConfig] = None) -> None:
        self.config = config or load_config()
        self.repo = TaskRepository(self.config.db_path)
        self.speaker = VoiceSpeaker(
            enabled=self.config.tts_enabled,
            rate_wpm=self.config.tts_rate_wpm,
            voice_name=self.config.tts_voice,
        )
        self.notifier = DesktopNotifier(
            repo=self.repo,
            config=self.config,
            speaker=self.speaker,
        )
        self.agent = KiueeAgent(repo=self.repo, config=self.config)
        self.daemon = ReminderDaemon(
            repo=self.repo,
            config=self.config,
            notifier=self.notifier,
        )
        self.listener = DesktopVoiceListener(language=self.config.stt_language)
        self._stop_flag = False
        self._awake_until: float = 0.0

    def execute_once(self, command: str, speak: bool = True) -> str:
        """Execute a single command string via Kiuee and optionally speak the response."""
        decision = self.agent.handle_command(command, source="desktop_cli", require_wake_word=False)
        reply = decision.reply if decision else "No command provided."
        if speak and self.config.tts_enabled:
            self.speaker.speak(reply, block=True)
        return reply

    def _on_voice_utterance(self, transcript: str) -> None:
        now_ts = time.time()
        wake_hit, remainder = strip_wake_word(transcript)

        # Accept utterance either if 'Hey Kiuee' was spoken OR within 12s active conversation window
        if not wake_hit and now_ts > self._awake_until:
            return

        print(f"\n🎙️  Heard: {transcript}")
        if wake_hit and not remainder:
            self._awake_until = now_ts + 15.0
            ack = "Yes! Kiuee is listening. What would you like to do?"
            print(f"🤖 Kiuee: {ack}")
            self.notifier.send_os_banner("🎙️ Kiuee Awake", "Listening for your task command...")
            self.speaker.speak(ack, block=False)
            return

        # Execute command
        self._awake_until = now_ts + 10.0
        target_cmd = transcript if wake_hit else f"Hey Kiuee {transcript}"
        decision = self.agent.handle_command(target_cmd, source="desktop_voice")
        if decision:
            print(f"🤖 Kiuee [{decision.intent}]: {decision.reply}\n> ", end="", flush=True)
            self.speaker.speak(decision.reply, block=False)

    def run(self, enable_voice: bool = True, enable_repl: bool = True) -> None:
        """Start background reminder daemon, optional voice wake-word thread, and interactive shell."""
        print(BANNER)
        print(f"📂 Database  : {self.config.db_path}")
        print(f"🧠 AI Brain  : {self.agent.llm.active_provider_label()}")
        print("🔔 Reminders : Active (Desktop OS Notifications + Spoken Alerts)")

        self.daemon.start()
        # Run an initial check on startup so pending tasks trigger a welcome digest
        self.daemon.check_once(include_pending_digest=True, os_alert=True)

        voice_thread: Optional[threading.Thread] = None
        if enable_voice:
            mic_ok, mic_msg = self.listener.is_microphone_available()
            if mic_ok:
                print('🎙️  Voice Mode: Online — Say "Hey Kiuee" anytime!')
                voice_thread = threading.Thread(
                    target=self.listener.run_continuous_loop,
                    args=(self._on_voice_utterance, lambda: self._stop_flag),
                    daemon=True,
                    name="KiueeVoiceLoop",
                )
                voice_thread.start()
            else:
                print(f"ℹ️  Voice Mic : Unavailable ({mic_msg}) — Hybrid Text + TTS + Reminders active.")

        if not enable_repl:
            print("\nRunning in background daemon mode. Press Ctrl+C to stop.")
            try:
                while not self._stop_flag:
                    time.sleep(1.0)
            except KeyboardInterrupt:
                self.shutdown()
            return

        print('\nType any command (e.g. "Hey Kiuee add lab report tomorrow 5pm", "pending tasks", or "exit"):\n')
        try:
            while not self._stop_flag:
                try:
                    line = input("You > ").strip()
                except EOFError:
                    break
                if not line:
                    continue
                if line.lower() in ("exit", "quit", "bye", ":q"):
                    farewell = "Goodbye! Kiuee signing off. Stay ahead of your deadlines!"
                    print(f"🤖 Kiuee: {farewell}")
                    self.speaker.speak(farewell, block=True)
                    break
                decision = self.agent.handle_command(line, source="desktop_text")
                if decision:
                    print(f"🤖 Kiuee [{decision.intent}]: {decision.reply}\n")
                    self.speaker.speak(decision.reply, block=False)
        except KeyboardInterrupt:
            print("\nShutting down Kiuee Desktop Assistant...")
        finally:
            self.shutdown()

    def run_hud(self) -> None:
        """Launch a compact always-on-top desktop Tkinter HUD for Kiuee."""
        import tkinter as tk

        self.daemon.start()
        root = tk.Tk()
        root.title("⚡ Kiuee • Queflow AI Assistant")
        root.geometry("460x320")
        root.configure(bg="#0b132b")
        try:
            root.attributes("-topmost", True)
        except Exception:
            pass

        header = tk.Label(
            root,
            text='⚡ Hey Kiuee — Desktop AI Task Assistant',
            fg="#7dd3fc",
            bg="#0b132b",
            font=("Helvetica", 14, "bold"),
            pady=10,
        )
        header.pack(fill="x")

        log_box = tk.Text(
            root,
            height=10,
            bg="#111d42",
            fg="#e2e8f0",
            insertbackground="#ffffff",
            relief="flat",
            padx=10,
            pady=8,
            wrap="word",
            font=("Helvetica", 11),
        )
        log_box.pack(fill="both", expand=True, padx=12, pady=(0, 8))
        log_box.insert(
            "end",
            "🤖 Kiuee: Say 'Hey Kiuee' or type a command below to add, complete, or delete tasks!\n\n",
        )
        log_box.configure(state="disabled")

        entry_frame = tk.Frame(root, bg="#0b132b")
        entry_frame.pack(fill="x", padx=12, pady=(0, 12))

        cmd_var = tk.StringVar()
        entry = tk.Entry(
            entry_frame,
            textvariable=cmd_var,
            bg="#1e293b",
            fg="#f8fafc",
            insertbackground="#ffffff",
            relief="flat",
            font=("Helvetica", 12),
        )
        entry.pack(side="left", fill="x", expand=True, ipady=6, padx=(0, 8))

        def append_msg(prefix: str, msg: str) -> None:
            log_box.configure(state="normal")
            log_box.insert("end", f"{prefix}: {msg}\n\n")
            log_box.see("end")
            log_box.configure(state="disabled")

        def send_cmd(_event: object = None) -> None:
            txt = cmd_var.get().strip()
            if not txt:
                return
            cmd_var.set("")
            append_msg("You", txt)
            decision = self.agent.handle_command(txt, source="desktop_hud")
            if decision:
                append_msg("🤖 Kiuee", decision.reply)
                self.speaker.speak(decision.reply, block=False)

        entry.bind("<Return>", send_cmd)
        send_btn = tk.Button(
            entry_frame,
            text="Send",
            command=send_cmd,
            bg="#2563eb",
            fg="#ffffff",
            relief="flat",
            padx=14,
            pady=5,
        )
        send_btn.pack(side="right")

        entry.focus_set()
        try:
            root.mainloop()
        finally:
            self.shutdown()

    def shutdown(self) -> None:
        self._stop_flag = True
        self.daemon.stop()
