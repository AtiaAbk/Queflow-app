"""Unit tests for English and Banglish natural datetime parsing."""

from datetime import datetime

from queflow.agent.time_parser import extract_natural_datetime


REF = datetime(2026, 12, 28, 10, 0, 0)


def test_relative_minutes_and_hours():
    dt1, clean1, matched1 = extract_natural_datetime("submit quiz in 30 minutes", reference=REF)
    assert matched1 is True
    assert dt1 == datetime(2026, 12, 28, 10, 30, 0)
    assert "submit quiz" in clean1

    dt2, _, matched2 = extract_natural_datetime("call mentor 2 ghonta por", reference=REF)
    assert matched2 is True
    assert dt2 == datetime(2026, 12, 28, 12, 0, 0)


def test_tomorrow_at_pm():
    dt, clean, matched = extract_natural_datetime("submit lab report tomorrow at 5:30 pm", reference=REF)
    assert matched is True
    assert dt == datetime(2026, 12, 29, 17, 30, 0)
    assert clean == "submit lab report"


def test_banglish_tonight_and_tomorrow_morning():
    dt_night, clean_n, m1 = extract_natural_datetime("assignment ajke rat 9 tay", reference=REF)
    assert m1 is True
    assert dt_night == datetime(2026, 12, 28, 21, 0, 0)
    assert clean_n == "assignment"

    dt_morn, clean_m, m2 = extract_natural_datetime("presentation kalke sokal 10 tay", reference=REF)
    assert m2 is True
    assert dt_morn == datetime(2026, 12, 29, 10, 0, 0)
    assert clean_m == "presentation"


def test_iso_explicit_datetime():
    dt, clean, matched = extract_natural_datetime("final exam 2026-12-31 14:15", reference=REF)
    assert matched is True
    assert dt == datetime(2026, 12, 31, 14, 15, 0)
    assert clean == "final exam"
