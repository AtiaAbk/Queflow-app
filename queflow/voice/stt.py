"""Microphone Speech-to-Text (STT) listener for the Kiuee Desktop Assistant."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Optional


@dataclass
class TranscriptResult:
    ok: bool
    text: str = ""
    error: str = ""


class DesktopVoiceListener:
    """Captures microphone audio and transcribes speech for 'Hey Kiuee' desktop mode."""

    def __init__(
        self,
        language: str = "en-US",
        phrase_time_limit: int = 9,
        pause_threshold: float = 0.8,
    ) -> None:
        self.language = language
        self.phrase_time_limit = phrase_time_limit
        self.pause_threshold = pause_threshold
        self._sr = None
        self._recognizer = None
        self._load_backend()

    def _load_backend(self) -> None:
        try:
            import speech_recognition as sr

            self._sr = sr
            self._recognizer = sr.Recognizer()
            self._recognizer.pause_threshold = self.pause_threshold
            self._recognizer.dynamic_energy_threshold = True
        except Exception:
            self._sr = None
            self._recognizer = None

    def is_microphone_available(self) -> Tuple_Status:
        """Check whether SpeechRecognition and an audio input backend (PyAudio) are ready."""
        if self._sr is None or self._recognizer is None:
            return False, "SpeechRecognition package not installed."
        try:
            with self._sr.Microphone() as _:
                return True, "Microphone ready"
        except Exception as exc:
            return False, str(exc)

    def calibrate(self, duration: float = 0.6) -> bool:
        if self._sr is None or self._recognizer is None:
            return False
        try:
            with self._sr.Microphone() as source:
                self._recognizer.adjust_for_ambient_noise(source, duration=duration)
            return True
        except Exception:
            return False

    def listen_once(self, timeout: float = 5.0) -> TranscriptResult:
        """Listen for a single spoken phrase from the default microphone."""
        if self._sr is None or self._recognizer is None:
            return TranscriptResult(ok=False, error="SpeechRecognition unavailable.")
        try:
            with self._sr.Microphone() as source:
                audio = self._recognizer.listen(
                    source,
                    timeout=timeout,
                    phrase_time_limit=self.phrase_time_limit,
                )
            transcript = self._recognizer.recognize_google(audio, language=self.language)
            return TranscriptResult(ok=True, text=transcript.strip())
        except Exception as exc:
            err_name = type(exc).__name__
            if err_name in ("WaitTimeoutError", "UnknownValueError"):
                return TranscriptResult(ok=False, error=err_name)
            return TranscriptResult(ok=False, error=f"{err_name}: {exc}")

    def run_continuous_loop(
        self,
        on_transcript: Callable[[str], None],
        stop_check: Callable[[], bool],
    ) -> None:
        """Continuously listen for utterances until stop_check() returns True."""
        self.calibrate(duration=0.6)
        while not stop_check():
            result = self.listen_once(timeout=4.0)
            if result.ok and result.text:
                on_transcript(result.text)


Tuple_Status = tuple[bool, str]
