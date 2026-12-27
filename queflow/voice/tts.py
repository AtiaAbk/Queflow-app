"""Cross-platform Text-to-Speech (TTS) engine for Kiuee (macOS `say`, pyttsx3, Linux spd-say)."""

from __future__ import annotations

import platform
import queue
import re
import shutil
import subprocess
import threading
from typing import Optional


