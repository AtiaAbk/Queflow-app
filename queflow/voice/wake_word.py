"""Wake-word detector for 'Hey Kiuee' with phonetic and fuzzy speech-to-text matching."""

from __future__ import annotations

import difflib
import re
from typing import Tuple

from queflow.config import WAKE_WORD_ALIASES


