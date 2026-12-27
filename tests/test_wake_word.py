"""Unit tests for 'Hey Kiuee' phonetic and fuzzy wake-word detection."""

from queflow.voice.wake_word import detect_wake_word, strip_wake_word


def test_exact_hey_kiuee_with_command():
    hit, rest = strip_wake_word("Hey Kiuee, add submit lab report tomorrow at 5pm")
    assert hit is True
    assert rest == "add submit lab report tomorrow at 5pm"


def test_wake_word_only_acknowledgement():
    hit, rest = strip_wake_word("Hey Kiuee!")
    assert hit is True
    assert rest == ""


