import collections
import pathlib
import tempfile

import pytest

from main import tokenize, count_words, process_file, find_text_files, format_results


def test_tokenize_basic():
    """Test tokenization of common cases and edge cases."""
    assert tokenize("Hello world!") == ["hello", "world"]
    assert tokenize("Don't stop") == ["don't", "stop"]
    assert tokenize("It's a test.") == ["it's", "a", "test"]
    # Hyphen splits into separate words
    assert tokenize("word-with-hyphen") == ["word", "with", "hyphen"]
    # Edge: empty string
    assert tokenize("") == []
    # Edge: only punctuation and numbers
    assert tokenize("!@#$% 123") == []


def test_count_words():
    """Word counting should produce correct frequencies."""
    tokens = ["a", "b", "a", "c", "b", "a"]
    counter = count_words(tokens)
    expected = collections.Counter({"a": 3, "b": 2, "c": 1})
    assert counter == expected

    # Edge: empty list
    assert count_words([]) == collections.Counter()


def test_process_file(tmp_path, capsys):
    """Process a real file and verify counter, also test missing file."""
    # Create a temporary text file
    f = tmp_path / "test.txt"
    f.write_text("Hello world! Hello again.", encoding="utf-8")
    counter = process_file(f)
    assert counter == collections.Counter({"hello": 2, "world": 1, "again": 1})

    # No stderr output for successful reads
    captured = capsys.readouterr()
    assert captured.err == ""

    # Edge: non‑existent file – should return empty Counter and warn
    missing = tmp_path / "none.txt"
    counter = process_file(missing)
    assert counter == collections.Counter()
    captured = capsys.readouterr()
    assert "Warning: Could not read" in captured.err


def test_find_text_files(tmp_path):
    """Collect .txt files recursively, skip other types, error on non‑dir."""
    # Build directory structure
    (tmp_path / "sub").mkdir()
    (tmp_path / "a.txt").touch()
    (tmp_path / "b.TXT").touch()          # case‑insensitive match
    (tmp_path / "c.pdf").touch()
    (tmp_path / "sub" / "d.txt").touch()

    result = find_text_files(tmp_path)
    expected = sorted([
        tmp_path / "a.txt",
        tmp_path / "b.TXT",
        tmp_path / "sub" / "d.txt",
    ])
    assert sorted(result) == expected

    # Edge: passing a file path, not a directory
    with pytest.raises(ValueError, match="Not a directory"):
        find_text_files(tmp_path / "a.txt")


def test_format_results():
    """Verify formatted output with and without data."""
    counter = collections.Counter({"hello": 5, "world": 3, "test": 1})

    # Only top-2 words
    output = format_results(counter, top_n=2)
    lines = output.splitlines()
    # Header + separator + 2 entries + separator + 2 summary lines
    assert len(lines) == 1 + 1 + 2 + 1 + 2
    assert "Total words:  9" in output
    assert "Unique words: 3" in output
    assert "hello" in output and "world" in output
    assert "test" not in output   # outside top_n

    # Edge: empty counter
    assert format_results(collections.Counter(), 10) == "No words found."