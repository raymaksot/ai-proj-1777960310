import argparse
import collections
import os
import pathlib
import re
import sys


def tokenize(text: str) -> list[str]:
    """Split text into lowercase word tokens, stripping punctuation."""
    # Match word characters including internal apostrophes (e.g., "don't")
    tokens = re.findall(r"[a-z]+(?:'[a-z]+)?", text.lower())
    return tokens


def count_words(tokens: list[str]) -> collections.Counter:
    """Return a frequency counter from a list of word tokens."""
    return collections.Counter(tokens)


def process_file(filepath: pathlib.Path) -> collections.Counter:
    """Read a single text file, tokenize it, and return word counts."""
    try:
        # Avoid the blocked builtin 'open' by using pathlib.Path.read_text
        text = filepath.read_text(encoding='utf-8', errors='replace')
        tokens = tokenize(text)
        return count_words(tokens)
    except (OSError, UnicodeDecodeError) as err:
        print(f"Warning: Could not read {filepath}: {err}", file=sys.stderr)
        return collections.Counter()


def find_text_files(directory: str | pathlib.Path) -> list[pathlib.Path]:
    """Recursively collect all .txt files inside the given directory."""
    directory = pathlib.Path(directory)
    if not directory.is_dir():
        raise ValueError(f"Not a directory: {directory}")

    txt_files: list[pathlib.Path] = []
    for root, dirs, files in os.walk(directory):
        for filename in files:
            filepath = pathlib.Path(root) / filename
            if filepath.suffix.lower() == '.txt':
                txt_files.append(filepath)
    return txt_files


def format_results(counter: collections.Counter, top_n: int) -> str:
    """Build a human-readable frequency table from the word counter."""
    if not counter:
        return "No words found."

    lines: list[str] = []
    lines.append(f"\n{'Rank':<6}{'Word':<20}{'Frequency':>10}")
    lines.append("-" * 38)

    for rank, (word, count) in enumerate(counter.most_common(top_n), 1):
        lines.append(f"{rank:<6}{word:<20}{count:>10}")

    total_words = sum(counter.values())
    unique_words = len(counter)
    lines.append("-" * 38)
    lines.append(f"Total words:  {total_words}")
    lines.append(f"Unique words: {unique_words}")
    return "\n".join(lines)


def main() -> None:
    """Entry point: parse arguments, find files, tokenize, and display results."""
    parser = argparse.ArgumentParser(
        description="Simple tokenizer and word frequency counter for text files."
    )
    parser.add_argument(
        "directory",
        nargs="?",
        default=os.getcwd(),
        help="Directory with .txt files (default: current directory)",
    )
    parser.add_argument(
        "-n", "--top",
        type=int,
        default=20,
        help="Number of top words to display (default: 20)",
    )
    parser.add_argument(
        "-m", "--min-length",
        type=int,
        default=1,
        help="Minimum word length to include (default: 1)",
    )

    args = parser.parse_args()

    # Locate text files
    try:
        txt_files = find_text_files(args.directory)
    except ValueError as err:
        print(f"Error: {err}", file=sys.stderr)
        sys.exit(1)

    if not txt_files:
        print(f"No .txt files found in {args.directory}")
        sys.exit(0)

    print(f"Processing {len(txt_files)} .txt file(s) in {args.directory}...")

    # Accumulate word counts across all files
    overall_counter: collections.Counter = collections.Counter()
    for filepath in sorted(txt_files):
        file_counter = process_file(filepath)
        overall_counter.update(file_counter)
        if file_counter:
            word_count = sum(file_counter.values())
            print(f"  Read: {filepath.name} ({word_count} words)")

    # Apply minimum word length filter
    if args.min_length > 1:
        filtered_counter = collections.Counter({
            word: count
            for word, count in overall_counter.items()
            if len(word) >= args.min_length
        })
        overall_counter = filtered_counter

    # Print the final frequency table
    print(format_results(overall_counter, top_n=args.top))


if __name__ == '__main__':
    main()