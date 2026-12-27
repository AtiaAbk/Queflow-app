"""Natural language date/time parser supporting English and Banglish expressions."""

from __future__ import annotations

import re
from datetime import datetime, timedelta
from typing import Optional, Tuple

from queflow.models import now_local


WEEKDAYS = {
    "monday": 0,
    "mon": 0,
    "sombar": 0,
    "tuesday": 1,
    "tue": 1,
    "tues": 1,
    "mongolbar": 1,
    "wednesday": 2,
    "wed": 2,
    "budhbar": 2,
    "thursday": 3,
    "thu": 3,
    "thurs": 3,
    "brihospotibar": 3,
    "friday": 4,
    "fri": 4,
    "shukrobar": 4,
    "saturday": 5,
    "sat": 5,
    "shonibar": 5,
    "sunday": 6,
    "sun": 6,
    "robibar": 6,
}

TIME_PERIOD_OFFSETS = {
    "morning": (9, 0),
    "sokal": (9, 0),
    "sokale": (9, 0),
    "noon": (12, 0),
    "dupur": (13, 0),
    "dupure": (13, 0),
    "afternoon": (15, 0),
    "bikal": (17, 0),
    "bikale": (17, 0),
    "evening": (19, 0),
    "sondha": (19, 0),
    "sondhay": (19, 0),
    "tonight": (21, 0),
    "night": (21, 0),
    "rat": (21, 0),
    "rate": (21, 0),
    "midnight": (23, 59),
}


