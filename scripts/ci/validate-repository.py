#!/usr/bin/env python3
"""Validate tracked files and determine whether a PR changes documentation only."""

import argparse
from pathlib import Path
import subprocess


ASSET_EXTENSIONS = {".gif", ".jpeg", ".jpg", ".mp4", ".png", ".svg", ".webm", ".webp"}
ECU_EXTENSIONS = {
    ".a2l", ".bin", ".damos", ".frf", ".hex", ".ihx", ".kp", ".mod", ".mot",
    ".mtproj", ".odx", ".ols", ".ori", ".rom", ".s19", ".s28", ".s37", ".sgo",
    ".srec", ".xdf",
}
SYNTHETIC_SAMPLES = {Path("Samples/all_datatypes.xdf")}


def git_list(*arguments: str) -> list[Path]:
    output = subprocess.check_output(("git", *arguments))
    return [Path(item.decode("utf-8", errors="surrogateescape")) for item in output.split(b"\0") if item]


def is_documentation(path: Path) -> bool:
    # Agent instructions and the PR template affect development, so validate these as code.
    if path.suffix == ".md" and not set(path.parts) & {".github", "AGENTS.md"}:
        return True
    return path.parts[0] == "docs" and path.suffix in ASSET_EXTENSIONS


def validate() -> bool:
    failed = False
    for path in git_list("ls-files", "-ciz", "--exclude-standard"):
        print(f"Generated or ignored file tracked: {path}")
        failed = True
    for path in git_list("ls-files", "-z"):
        if path.suffix.lower() in ECU_EXTENSIONS and path not in SYNTHETIC_SAMPLES:
            print(f"ECU data file tracked: {path}. Use generated synthetic fixtures.")
            failed = True
    markers = subprocess.run(
        ("git", "grep", "--cached", "-nI", "-E", r"^(<{7} |>{7} |\|{7} )"), check=False
    )
    return not failed and markers.returncode == 1


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scope", metavar="BASE_SHA")
    args = parser.parse_args()
    if args.scope is not None:
        paths = git_list("diff", "--name-only", "-z", "--no-renames", args.scope, "HEAD", "--") if args.scope else []
        print("docs_only=" + str(bool(paths) and all(map(is_documentation, paths))).lower())
        return 0
    return 0 if validate() else 1


if __name__ == "__main__":
    raise SystemExit(main())
