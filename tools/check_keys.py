#!/usr/bin/env python3
"""Fail if a generated key or a results field carries operative statute text.

Heading titles are capped at 80 characters. Official Act titles in
results/editions.jsonl are capped at 200. A sentence (treaty article text,
a point that begins "(b)", a line with "hogy" and a long predicate) is never
a key and never a citation field. An alcím title that reads as a numbered list
item (a defined term with its definition, or a point that starts in lowercase)
is never a key either.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from tools.hu_law import (  # noqa: E402
    ACT_TITLE_CAP,
    FIELD_CAP,
    KEY_CAP,
    TITLE_CAP,
    looks_like_sentence,
    reads_as_list_item,
)

LEAN_STRING = re.compile(r'"(?:\\.|[^"\\])*"')
NAME_FIELDS = {"title", "amendedBy"}


def unescape(literal: str) -> str:
    body = literal[1:-1]
    return body.replace('\\"', '"').replace("\\\\", "\\")


def heading_title(segment: str) -> str:
    if segment.startswith("part:"):
        return segment[len("part:") :]
    _head, sep, title = segment.partition(" ")
    return title if sep else ""


def key_problem(key: str) -> str | None:
    if len(key) > KEY_CAP:
        return f"longer than {KEY_CAP} characters"
    for segment in key.split("/"):
        title = heading_title(segment)
        if not title:
            continue
        if len(title) > TITLE_CAP:
            return f"heading title longer than {TITLE_CAP} characters"
        if looks_like_sentence(title):
            return "heading title looks like a sentence"
        if segment.startswith("alcim:") and reads_as_list_item(title):
            return "alcím title reads as a list item or a definition"
    return None


def field_problem(name: str, value: str) -> str | None:
    if name in NAME_FIELDS:
        if len(value) > ACT_TITLE_CAP:
            return f"longer than {ACT_TITLE_CAP} characters"
        return None
    if len(value) > FIELD_CAP:
        return f"longer than {FIELD_CAP} characters"
    if looks_like_sentence(value):
        return "looks like a sentence"
    return None


def check_tree(root: Path | None = None) -> list[str]:
    root = root or ROOT
    problems: list[str] = []
    keys_dir = root / "HuLaw" / "Keys"
    if not keys_dir.is_dir():
        return ["missing HuLaw/Keys"]
    for path in sorted(keys_dir.glob("*.lean")):
        text = path.read_text(encoding="utf-8")
        for literal in LEAN_STRING.findall(text):
            key = unescape(literal)
            reason = key_problem(key)
            if reason:
                problems.append(f"{path.relative_to(root)}: {reason}: {key[:120]}")
                if len(problems) >= 40:
                    return problems
    results = root / "results"
    for path in sorted(results.glob("*.jsonl")):
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
            if not line.strip():
                continue
            row = json.loads(line)
            for name, value in row.items():
                if not isinstance(value, str):
                    continue
                reason = field_problem(name, value)
                if reason:
                    problems.append(
                        f"{path.relative_to(root)}:{number} {name} {reason}: {value[:120]}"
                    )
                    if len(problems) >= 40:
                        return problems
    return problems


def main() -> None:
    problems = check_tree()
    if problems:
        print(f"check_keys failed ({len(problems)} shown)")
        for problem in problems:
            print(problem)
        raise SystemExit(1)
    print("check_keys ok")


if __name__ == "__main__":
    main()
