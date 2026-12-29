"""Check links, demo labels and confidential patterns before publishing.

  python tools/check_repo.py [--terms PRIVATE_FILE]

PRIVATE_FILE lists blocked words, one per line, and stays outside the repository.
"""
from __future__ import annotations

import argparse
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PATTERNS = {
    "email address": r"[\w.+-]+@[\w-]+\.[A-Za-z]{2,}",
    "money amount": r"[$\u20ac\u00a3]\s?\d",
    "network path": r"\\\\[A-Za-z0-9]",
    "local path": r"\b[A-Za-z]:[\\/](?!/)",
    "credential": r"(?i)\b(password|pwd|secret|token|api[_ -]?key)\s*[=:]\s*\S+",
    "UUID": r"(?i)\b[0-9a-f]{8}-(?:[0-9a-f]{4}-){3}[0-9a-f]{12}\b",
    "IP address": r"\b\d{1,3}(?:\.\d{1,3}){3}\b",
    "long identifier": r"\b[A-Z]{2,}\d{5,}",
    "web link": r"https?://(?!www\.w3\.org/)",
}


def check(terms: list[str]) -> tuple[int, int, list[str]]:
    problems: list[str] = []
    files = [f for f in ROOT.rglob("*") if f.is_file()
             and not {".git", "__pycache__"} & set(f.relative_to(ROOT).parts)]
    images = 0
    for f in files:
        name = f.relative_to(ROOT).as_posix()
        for term in terms:
            if re.search(rf"(?<![A-Za-z0-9]){re.escape(term)}(?![A-Za-z0-9])", name, re.I):
                problems.append(f"{name}: blocked term in file name")
        if f.suffix == ".png":
            images += 1
            if not (ROOT / "web" / f"{f.stem}.html").exists():
                problems.append(f"{name}: image does not match a synthetic demo")
            continue
        try:
            text = f.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            problems.append(f"{name}: unexpected file type; review it by hand")
            continue
        for number, line in enumerate(text.splitlines(), 1):
            if name != "tools/check_repo.py":
                problems += [f"{name}:{number}: possible {label}"
                             for label, pattern in PATTERNS.items() if re.search(pattern, line)]
            problems += [f"{name}:{number}: blocked term" for t in terms
                         if re.search(rf"(?<!\w){re.escape(t)}(?!\w)", line, re.I)]
        if f.suffix == ".html" and "Illustrative demo." not in text:
            problems.append(f"{name}: missing demo label")
        if f.suffix == ".md":
            targets = re.findall(r"\]\(([^)#\s]+)", text) + re.findall(r'(?:href|src)="([^"#]+)"', text)
            problems += [f"{name}: broken link {t}" for t in targets
                         if "://" not in t and not Path(os.path.normpath(f.parent / t)).exists()]
    return len(files), images, problems


def main() -> int:
    parser = argparse.ArgumentParser(description="Check the repository before publishing.")
    parser.add_argument("--terms", type=Path, help="private file of blocked words")
    args = parser.parse_args()
    lines = args.terms.read_text(encoding="utf-8").splitlines() if args.terms else []
    terms = [t.strip() for t in lines if t.strip() and not t.startswith("#")]
    files, images, problems = check(terms)
    for problem in problems:
        print("FAIL", problem)
    print(f"Checked {files} files and {len(terms)} private terms: {len(problems)} problem(s). "
          f"Review the {images} images by eye.")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
