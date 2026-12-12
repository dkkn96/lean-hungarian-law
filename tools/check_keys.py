#!/usr/bin/env python3
"""Fail if generated string data or a results field looks like operative text.

Heading titles are capped at 80 characters. Official Act titles in
results/editions.jsonl are capped at 200. A sentence (treaty article text,
a point that begins "(b)", a line with "hogy" and a long predicate) is never
a key and never a citation field. An alcím title that reads as a numbered list
item (a defined term with its definition, or a point that starts in lowercase)
is never a key either. The generated Gen and Index modules contain only
structural identifiers and targets. Their Lean strings use the generator's
quote-and-backslash escaping. Diagnostics never print string values.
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

NAME_FIELDS = {"title", "amendedBy"}
# A slash in a label such as 24/B or a short title is not a new heading.
HEADING_BOUNDARY = re.compile(r"/(?=(?:konyv|resz|part|cim|fejezet|alcim):)")


def scan_lean_strings(text: str) -> tuple[list[tuple[int, str, str | None]], list[tuple[int, str]]]:
    """Return generated string literals and lexical issues without exposing values.

    The emitter escapes only quotes and backslashes and replaces line feeds
    with spaces. Comments are skipped, including nested Lean block comments.
    """
    literals: list[tuple[int, str, str | None]] = []
    issues: list[tuple[int, str]] = []
    index = 0
    line = 1
    length = len(text)

    while index < length:
        if text.startswith("--", index):
            end = text.find("\n", index + 2)
            if end < 0:
                break
            line += 1
            index = end + 1
            continue

        if text.startswith("/-", index):
            comment_line = line
            index += 2
            depth = 1
            while index < length and depth:
                if text.startswith("/-", index):
                    depth += 1
                    index += 2
                elif text.startswith("-/", index):
                    depth -= 1
                    index += 2
                else:
                    if text[index] == "\n":
                        line += 1
                    index += 1
            if depth:
                issues.append((comment_line, "unterminated block comment"))
                break
            continue

        if text[index] != '"':
            if text[index] == "\n":
                line += 1
            index += 1
            continue

        start = index
        start_line = line
        index += 1
        value: list[str] = []
        issue: str | None = None
        closed = False
        while index < length:
            char = text[index]
            if char == '"':
                index += 1
                closed = True
                break
            if char in "\r\n":
                issue = "line break in string literal"
                if char == "\n":
                    line += 1
                break
            if char == "\\":
                if index + 1 >= length:
                    issue = "unfinished escape in string literal"
                    index += 1
                    break
                escaped = text[index + 1]
                if escaped not in {'"', "\\"}:
                    issue = "unsupported escape in generated string literal"
                else:
                    value.append(escaped)
                index += 2
                continue
            value.append(char)
            index += 1

        if not closed and issue is None:
            issue = "unterminated string literal"
        if issue:
            issues.append((start_line, issue))
            # A broken literal can make the rest of the file ambiguous. Do not
            # guess where its contents end or report strings from that tail.
            if not closed:
                break
            continue

        line_start = text.rfind("\n", 0, start) + 1
        context = text[line_start:start]
        match = re.search(r"\b(site|targetAct|target)\s*:=\s*$", context)
        field_name = match.group(1) if match else None
        literals.append((start_line, "".join(value), field_name))

    return literals, issues


def heading_title(segment: str) -> str:
    if segment.startswith("part:"):
        return segment[len("part:") :]
    _head, sep, title = segment.partition(" ")
    return title if sep else ""


def key_problem(key: str) -> str | None:
    if len(key) > KEY_CAP:
        return f"longer than {KEY_CAP} characters"
    for segment in HEADING_BOUNDARY.split(key):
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
    generated_files = sorted(keys_dir.glob("*.lean"))
    generated_files.extend(sorted((root / "HuLaw" / "Gen").glob("*.lean")))
    index = root / "HuLaw" / "Index.lean"
    if index.is_file():
        generated_files.append(index)
    for path in generated_files:
        text = path.read_text(encoding="utf-8")
        literals, lexical_issues = scan_lean_strings(text)
        for line, issue in lexical_issues:
            problems.append(f"{path.relative_to(root)}:{line}: {issue}")
            if len(problems) >= 40:
                return problems
        for line, value, field_name in literals:
            if field_name in {"site", "targetAct"}:
                reason = field_problem(field_name, value)
            else:
                reason = key_problem(value)
            if reason:
                field = field_name or "string"
                problems.append(f"{path.relative_to(root)}:{line} {field}: {reason}")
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
                    problems.append(f"{path.relative_to(root)}:{number} {name} {reason}")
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
