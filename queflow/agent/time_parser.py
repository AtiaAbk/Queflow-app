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


def extract_natural_datetime(
    text: str,
    reference: Optional[datetime] = None,
    default_offset_minutes: int = 60,
) -> Tuple[datetime, str, bool]:
    """
    Parse natural language datetime from English or Banglish command text.

    Returns:
        (parsed_datetime, cleaned_text_without_time_tokens, matched_explicit_time)
    """
    ref = (reference or now_local()).replace(second=0, microsecond=0)
    working = text.strip()

    # 1. Explicit ISO or slash date + optional time: 2026-12-29 15:30 / 29/12/2026 5:30 pm
    iso_match = re.search(
        r"\b(\d{4}-\d{1,2}-\d{1,2})(?:[ T]+(\d{1,2}:\d{2}(?::\d{2})?\s*(?:am|pm)?))?\b",
        working,
        flags=re.IGNORECASE,
    )
    if iso_match:
        date_part = iso_match.group(1)
        time_part = (iso_match.group(2) or "09:00").strip()
        dt = _try_parse_date_time(date_part, time_part, ref)
        if dt:
            cleaned = _strip_span(working, iso_match.span())
            return dt, cleaned, True

    slash_match = re.search(
        r"\b(\d{1,2}/\d{1,2}/\d{4})(?:\s+(\d{1,2}(?::\d{2})?\s*(?:am|pm)?))?\b",
        working,
        flags=re.IGNORECASE,
    )
    if slash_match:
        date_part = slash_match.group(1)
        time_part = (slash_match.group(2) or "09:00").strip()
        dt = _try_parse_date_time(date_part, time_part, ref)
        if dt:
            cleaned = _strip_span(working, slash_match.span())
            return dt, cleaned, True

    # 2. Relative offsets: "in 20 minutes", "after 2 hours", "30 min pore", "2 ghonta por"
    rel_en = re.search(
        r"\b(?:in|after|within)\s+(\d+)\s*(minutes?|mins?|m|hours?|hrs?|h|days?|d)\b",
        working,
        flags=re.IGNORECASE,
    )
    if rel_en:
        amount = int(rel_en.group(1))
        unit = rel_en.group(2).lower()
        dt = _apply_relative_offset(ref, amount, unit)
        cleaned = _strip_span(working, rel_en.span())
        return dt, cleaned, True

    rel_bn = re.search(
        r"\b(\d+)\s*(minutes?|mins?|minit|ghonta|hours?|hrs?|din|days?)\s*(?:por|pore|later)\b",
        working,
        flags=re.IGNORECASE,
    )
    if rel_bn:
        amount = int(rel_bn.group(1))
        unit = rel_bn.group(2).lower()
        dt = _apply_relative_offset(ref, amount, unit)
        cleaned = _strip_span(working, rel_bn.span())
        return dt, cleaned, True

    # 3. Determine target date offset (today / tomorrow / day after / weekday)
    day_offset = 0
    matched_day = False

    day_after_re = re.search(r"\b(day after tomorrow|porshu|agamilkal por)\b", working, re.I)
    tomorrow_re = re.search(r"\b(tomorrow|tmrw|kalke|kalker|kal|agami\s*kal)\b", working, re.I)
    today_re = re.search(r"\b(today|ajke|ajker|aj)\b", working, re.I)

    if day_after_re:
        day_offset = 2
        matched_day = True
        working = _strip_span(working, day_after_re.span())
    elif tomorrow_re:
        day_offset = 1
        matched_day = True
        working = _strip_span(working, tomorrow_re.span())
    elif today_re:
        day_offset = 0
        matched_day = True
        working = _strip_span(working, today_re.span())
    else:
        for wd_name, wd_idx in WEEKDAYS.items():
            wd_re = re.search(rf"\b(?:next\s+|on\s+)?{wd_name}\b", working, re.I)
            if wd_re:
                current_wd = ref.weekday()
                delta = (wd_idx - current_wd) % 7
                if delta == 0:
                    delta = 7
                day_offset = delta
                matched_day = True
                working = _strip_span(working, wd_re.span())
                break

    # 4. Extract period hint (sokal/morning, rat/night, bikal/afternoon, evening/tonight)
    period_hint: Optional[str] = None
    for period_word in sorted(TIME_PERIOD_OFFSETS.keys(), key=len, reverse=True):
        p_re = re.search(rf"\b(?:this\s+|in\s+the\s+)?{period_word}\b", working, re.I)
        if p_re:
            period_hint = period_word
            working = _strip_span(working, p_re.span())
            break

    # 5. Extract clock time: "at 5:30 pm", "5pm", "17:45", "9 tay", "10:30 e"
    clock_hour: Optional[int] = None
    clock_min: int = 0
    matched_clock = False

    ampm_re = re.search(
        r"\b(?:at|by|around)?\s*(\d{1,2})(?::(\d{2}))?\s*(a\.?m\.?|p\.?m\.?)\b",
        working,
        re.I,
    )
    bn_tay_re = re.search(
        r"\b(\d{1,2})(?::(\d{2}))?\s*(?:tay|ta|tar\s*somoy|taye)\b",
        working,
        re.I,
    )
    mil_re = re.search(r"\b(?:at|by)?\s*([01]?\d|2[0-3]):([0-5]\d)\b", working, re.I)

    if ampm_re:
        h = int(ampm_re.group(1))
        m = int(ampm_re.group(2) or 0)
        meridiem = ampm_re.group(3).lower().replace(".", "")
        if meridiem == "pm" and h < 12:
            h += 12
        elif meridiem == "am" and h == 12:
            h = 0
        clock_hour, clock_min = h % 24, m
        matched_clock = True
        working = _strip_span(working, ampm_re.span())
    elif bn_tay_re:
        h = int(bn_tay_re.group(1))
        m = int(bn_tay_re.group(2) or 0)
        if period_hint in ("afternoon", "bikal", "bikale", "evening", "sondha", "sondhay", "tonight", "night", "rat", "rate", "dupur", "dupure"):
            if 1 <= h < 12:
                h += 12
        elif period_hint in ("morning", "sokal", "sokale") and h == 12:
            h = 0
        elif not matched_day and h <= 12:
            # Disambiguate closest future occurrence
            candidate_am = ref.replace(hour=h % 24, minute=m)
            if candidate_am <= ref and h < 12:
                h += 12
        clock_hour, clock_min = h % 24, m
        matched_clock = True
        working = _strip_span(working, bn_tay_re.span())
    elif mil_re:
        h = int(mil_re.group(1))
        m = int(mil_re.group(2))
        if period_hint in ("evening", "night", "rat", "rate", "tonight", "bikal", "bikale") and 1 <= h < 12:
            h += 12
        clock_hour, clock_min = h % 24, m
        matched_clock = True
        working = _strip_span(working, mil_re.span())

    if matched_day or matched_clock or period_hint:
        target_date = (ref + timedelta(days=day_offset)).date()
        if matched_clock and clock_hour is not None:
            dt = datetime.combine(target_date, datetime.min.time()).replace(
                hour=clock_hour, minute=clock_min
            )
        elif period_hint:
            ph, pm = TIME_PERIOD_OFFSETS[period_hint]
            dt = datetime.combine(target_date, datetime.min.time()).replace(hour=ph, minute=pm)
        else:
            # Matched day like "tomorrow" with no clock -> default 9:00 AM (or +1h if today)
            if day_offset == 0:
                dt = ref + timedelta(minutes=default_offset_minutes)
            else:
                dt = datetime.combine(target_date, datetime.min.time()).replace(hour=9, minute=0)

        # If user gave only a clock time like "at 8pm" and it already passed today, roll to tomorrow
        if not matched_day and dt <= ref:
            dt += timedelta(days=1)

        cleaned = _tidy_connectors(working)
        return dt, cleaned, True

    # Default fallback: +default_offset_minutes from reference
    fallback_dt = ref + timedelta(minutes=default_offset_minutes)
    return fallback_dt, _tidy_connectors(working), False


def _apply_relative_offset(ref: datetime, amount: int, unit: str) -> datetime:
    if unit.startswith(("h", "ghonta")):
        return ref + timedelta(hours=amount)
    if unit.startswith(("d", "din")):
        return ref + timedelta(days=amount)
    return ref + timedelta(minutes=amount)


def _try_parse_date_time(date_str: str, time_str: str, ref: datetime) -> Optional[datetime]:
    combined = f"{date_str.strip()} {time_str.strip()}"
    formats = (
        "%Y-%m-%d %H:%M:%S",
        "%Y-%m-%d %H:%M",
        "%Y-%m-%d %I:%M %p",
        "%Y-%m-%d %I%p",
        "%d/%m/%Y %H:%M",
        "%d/%m/%Y %I:%M %p",
        "%d/%m/%Y %I%p",
    )
    norm_combined = re.sub(r"\s+(am|pm)$", lambda m: " " + m.group(1).upper(), combined, flags=re.I)
    for fmt in formats:
        try:
            return datetime.strptime(norm_combined, fmt)
        except ValueError:
            continue
    return None


def _strip_span(text: str, span: Tuple[int, int]) -> str:
    return (text[: span[0]] + " " + text[span[1] :]).strip()


def _tidy_connectors(text: str) -> str:
    out = re.sub(r"\s+", " ", text).strip()
    out = re.sub(r"\b(at|on|by|for|around)\s*$", "", out, flags=re.I).strip()
    return out.strip(" ,.-")
