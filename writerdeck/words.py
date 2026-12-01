"""Word counting. A word is a whitespace-separated token with a letter or digit
in it, so Markdown furniture (``#``, ``---``, ``*``, ``>``) is not counted."""

from functools import lru_cache


@lru_cache(maxsize=8192)
def count_line(line):
    total = 0
    for token in line.split():
        if token.isalnum():
            total += 1
        else:
            for char in token:
                if char.isalnum():
                    total += 1
                    break
    return total


def count_lines(lines):
    return sum(count_line(line) for line in lines)


def count_text(text):
    return count_lines(text.split("\n"))
