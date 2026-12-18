#!/usr/bin/env python3
"""Check native string tables, keys and placeholder types across locales."""

from collections import Counter
from pathlib import Path
import re


ENTRY = re.compile(r'"((?:[^"\\]|\\["\\nrt])*)"\s*=\s*"((?:[^"\\]|\\["\\nrt])*)";')
COMMENT = re.compile(r'/\*.*?\*/|//[^\n]*', re.DOTALL)
SPACE = re.compile(r"\s+")
PLACEHOLDER = re.compile(r"%%|%(?:(\d+)\$)?(@|lld|ld|d|u|f|s)")


def placeholders(text: str) -> Counter:
    arguments = []
    for match in PLACEHOLDER.finditer(text):
        index, kind = match.groups()
        if kind:
            arguments.append((int(index) if index else len(arguments) + 1, kind))
    return Counter(arguments)


def read_strings(path: Path) -> dict[str, str]:
    strings = {}
    text = path.read_text(encoding="utf-8")
    offset = 0
    while offset < len(text):
        match = SPACE.match(text, offset)
        if match:
            offset = match.end()
            continue
        match = COMMENT.match(text, offset)
        if match:
            offset = match.end()
            continue
        entry = ENTRY.match(text, offset)
        line = text.count("\n", 0, offset) + 1
        if not entry:
            raise ValueError(f"{path}:{line}: invalid .strings entry")
        key, value = entry.groups()
        if key in strings:
            raise ValueError(f"{path}:{line}: duplicate key {key!r}")
        strings[key] = value
        offset = entry.end()
    return strings


def main() -> int:
    directory = Path("Localization")
    german = read_strings(directory / "de.lproj/Localizable.strings")
    english = read_strings(directory / "en.lproj/Localizable.strings")
    failed = False
    for key in sorted(set(german) - set(english)):
        print(f"Missing English translation: {key}")
        failed = True
    tables = sorted(directory.glob("*.lproj"))
    for locale in tables:
        path = locale / "Localizable.strings"
        for key, value in read_strings(path).items():
            if placeholders(key) != placeholders(value):
                print(f"{path}: format arguments differ: {key!r} -> {value!r}")
                failed = True
    print(f"Validated {len(tables)} native language tables")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
