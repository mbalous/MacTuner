#!/usr/bin/env python3
"""Check native and browser localization files and format arguments."""

from collections import Counter
import json
from pathlib import Path
import re


ENTRY = re.compile(r'"((?:[^"\\]|\\["\\nrt])*)"\s*=\s*"((?:[^"\\]|\\["\\nrt])*)";')
COMMENT = re.compile(r'/\*.*?\*/|//[^\n]*', re.DOTALL)
SPACE = re.compile(r"\s+")
PRINTF = r"%(?:(\d+)\$)?(@|lld|ld|d|u|s|(?:\.\d+)?f)"
NATIVE_FORMAT = re.compile(r"%%|" + PRINTF)
WEB_FORMAT = re.compile(r"\{(\d+)\}|" + PRINTF)


def placeholders(text: str, web: bool) -> Counter:
    arguments = Counter()
    sequential = 1
    pattern = WEB_FORMAT if web else NATIVE_FORMAT
    for match in pattern.finditer(text):
        *brace, index, kind = match.groups()
        if brace and brace[0] is not None:
            arguments[(int(brace[0]) + 1, "@")] += 1
        if kind:
            arguments[(int(index) if index else sequential, kind)] += 1
            if index is None:
                sequential += 1
    return arguments


def check_formats(name: str, strings: dict[str, str], *, web: bool = False) -> bool:
    failed = False
    for key, value in strings.items():
        if placeholders(key, web) != placeholders(value, web):
            print(f"{name}: format arguments differ: {key!r} -> {value!r}")
            failed = True
    return not failed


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
        if not check_formats(str(path), read_strings(path)):
            failed = True
    web_path = Path("web/apps/studio/src/lib/locales.json")
    web_tables = json.loads(web_path.read_text(encoding="utf-8"))
    if set(web_tables) != {path.stem for path in tables}:
        print(f"{web_path}: locale codes differ from the native tables")
        failed = True
    for locale, table in web_tables.items():
        if not check_formats(f"{web_path} ({locale})", table["strings"], web=True):
            failed = True
    print(f"Checked {len(tables)} native and {len(web_tables)} browser language tables")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
