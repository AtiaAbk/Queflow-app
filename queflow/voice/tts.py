"""Cross-platform Text-to-Speech (TTS) engine for Kiuee (macOS `say`, pyttsx3, Linux spd-say)."""

from __future__ import annotations

import platform
import queue
import re
import shutil
import subprocess
import threading
from typing import Optional


def sanitize_for_speech(text: str) -> str:
    """Remove markdown symbols and emoji glyphs for natural spoken output."""
    cleaned = re.sub(r"[*_`~#>]+", " ", text)
    # Strip common emoji unicode blocks
    cleaned = re.sub(
        r"[\U0001F300-\U0001FAFF\u2600-\u27BF\uFE0F✔️✅❌⏳📌📊📈➕🗑🔔⚡🟢🔴]+",
        " ",
        cleaned,
    )
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    return cleaned


class VoiceSpeaker:
    """Asynchronous non-blocking speech synthesizer for Kiuee."""

    def __init__(
        self,
        enabled: bool = True,
        rate_wpm: int = 185,
        voice_name: str = "Samantha",
    ) -> None:
        self.enabled = enabled
        self.rate_wpm = rate_wpm
        self.voice_name = voice_name
        self._queue: "queue.Queue[Optional[str]]" = queue.Queue()
        self._system = platform.system().lower()
        self._say_bin = shutil.which("say") if self._system == "darwin" else None
        self._espeak_bin = shutil.which("spd-say") or shutil.which("espeak")
        self._worker: Optional[threading.Thread] = None

    def _ensure_worker(self) -> None:
        if self._worker is None or not self._worker.is_alive():
            self._worker = threading.Thread(target=self._run_loop, daemon=True, name="KiueeTTS")
            self._worker.start()

    def speak(self, text: str, block: bool = False) -> bool:
        """Speak text aloud if TTS is enabled."""
        if not self.enabled or not text or not text.strip():
            return False
        spoken = sanitize_for_speech(text)
        if not spoken:
            return False

        if block:
            return self._speak_sync(spoken)

        self._ensure_worker()
        self._queue.put(spoken)
        return True

    def _run_loop(self) -> None:
        while True:
            phrase = self._queue.get()
            if phrase is None:
                break
            try:
                self._speak_sync(phrase)
            except Exception:
                pass
            finally:
                self._queue.task_done()

    def _speak_sync(self, phrase: str) -> bool:
        # 1. Native macOS `say` utility (smooth, zero GIL lockups)
        if self._say_bin:
            cmd = [self._say_bin, "-r", str(self.rate_wpm)]
            if self.voice_name:
                cmd.extend(["-v", self.voice_name])
            cmd.append(phrase)
            res = subprocess.run(cmd, check=False, capture_output=True)
            if res.returncode == 0:
                return True
            # Retry without specific voice name in case voice isn't installed
            res2 = subprocess.run(
                [self._say_bin, "-r", str(self.rate_wpm), phrase],
                check=False,
                capture_output=True,
            )
            return res2.returncode == 0

        # 2. Cross-platform pyttsx3 fallback (Windows SAPI5 / Linux)
        try:
            import pyttsx3

            engine = pyttsx3.init()
            engine.setProperty("rate", self.rate_wpm)
            engine.say(phrase)
            engine.runAndWait()
            return True
        except Exception:
            pass

        # 3. Linux CLI fallback
        if self._espeak_bin:
            res = subprocess.run([self._espeak_bin, phrase], check=False, capture_output=True)
            return res.returncode == 0

        return False
