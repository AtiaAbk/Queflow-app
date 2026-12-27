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

