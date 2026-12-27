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


def test_phonetic_stt_aliases():
    variants = [
        "hey queue what tasks are pending",
        "Hey Cue delete assignment",
        "hey kiwi mark homework done",
        "hi kiui snooze report by 15 minutes",
        "ok kiuee clear expired tasks",
        "hey kyuee show summary",
    ]
    for phrase in variants:
        assert detect_wake_word(phrase) is True, f"Failed wake detection for: {phrase}"


def test_non_wake_utterance_not_flagged():
    hit, rest = strip_wake_word("buy milk and eggs tomorrow morning")
    assert hit is False
    assert rest == "buy milk and eggs tomorrow morning"
