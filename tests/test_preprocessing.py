from phrase_search.preprocessing import (
    lowercase_text,
    remove_punctuation,
    tokenize_words,
)


def test_lowercase_text():
    assert lowercase_text("TCP and UDP") == "tcp and udp"


def test_remove_punctuation_keeps_words_separate():
    assert remove_punctuation("TCP/IP, routing!") == "TCP IP  routing "


def test_tokenize_words_splits_on_whitespace():
    assert tokenize_words("sliding window protocol") == [
        "sliding",
        "window",
        "protocol",
    ]
