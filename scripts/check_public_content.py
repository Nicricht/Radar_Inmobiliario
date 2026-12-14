"""Check public-facing project files for common personal-data and secret patterns."""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEXT_SUFFIXES = {".py", ".md", ".toml", ".yml", ".yaml", ".txt", ".json"}

PATTERNS = {
    "email address": re.compile(
        r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b",
        re.IGNORECASE,
    ),
    "Chilean ID number": re.compile(
        r"\b\d{7,8}-[\dkK]\b",
        re.IGNORECASE,
    ),
    "Chilean mobile number": re.compile(
        r"(?<!\d)(?:\+?56[\s.-]?)?9[\s.-]?\d{4}[\s.-]?\d{4}(?!\d)"
    ),
    "API credential": re.compile(
        r"\b(?:sk-[A-Za-z0-9]{20,}|gh[pousr]_[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16})\b"
    ),
}

EXCLUDED_DIRS = {
    ".git",
    ".venv",
    "__pycache__",
    ".pytest_cache",
    ".streamlit/secrets.toml",
}


def scan_public_files() -> list[str]:
    findings: list[str] = []

    for path in ROOT.rglob("*"):
        if not path.is_file() or path.suffix.lower() not in TEXT_SUFFIXES:
            continue

        relative = path.relative_to(ROOT)
        if any(part in EXCLUDED_DIRS for part in relative.parts):
            continue

        try:
            content = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue

        for label, pattern in PATTERNS.items():
            if pattern.search(content):
                findings.append(f"{relative}: possible {label}")

    return findings


if __name__ == "__main__":
    problems = scan_public_files()
    if problems:
        print("Public-content privacy check failed:")
        for problem in problems:
            print(f"- {problem}")
        sys.exit(1)

    print("Public-content privacy check passed.")
