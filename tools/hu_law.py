#!/usr/bin/env python3
"""Structure of Hungarian Acts from a Lexifina hungary-law snapshot.

The snapshot is a local cache. Callers keep provision identifiers, hierarchy
and citation targets. Statutory prose is not written out.
"""

from __future__ import annotations

import re
from collections import Counter
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path

ROMAN_VALUES = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100, "D": 500, "M": 1000}

ORDINAL_WORDS = {
    "ELSŐ": "1",
    "MÁSODIK": "2",
    "HARMADIK": "3",
    "NEGYEDIK": "4",
    "ÖTÖDIK": "5",
    "HATODIK": "6",
    "HETEDIK": "7",
    "NYOLCADIK": "8",
    "KILENCEDIK": "9",
    "TIZEDIK": "10",
}

# Used only when the text's own "a továbbiakban" definition is absent.
# A definition that names a different Act is never overwritten.
SEED_ABBREV = {
    "Ptk": "2013-V",
    "Btk": "2012-C",
    "Pp": "2016-CXXX",
    "Tpvt": "1996-LVII",
    "Jat": "2010-CXXX",
    "Be": "2017-XC",
    "Mt": "2012-I",
    "Ákr": "2016-CL",
    "Akr": "2016-CL",
    "Kp": "2017-I",
    "Kbt": "2015-CXLIII",
}

# Statutory short names that may introduce a section directly when global
# abbreviation lookup is inconclusive. See Act 2017-CLIII, § 132.
SECTION_SHORT_NAMES = {"Avt": "2017-CLIII"}
SHORT_TOKEN = r"[A-ZÁÉÍÓÖŐÚÜŰ]\w*"
DIRECT_SHORT_NAME_RE = re.compile(rf"(?<![\w.])({SHORT_TOKEN}(?:\. tv)?)\.[ \t]+(?=\d)")
LOCAL_DECLARATION_RE = re.compile(
    rf"\(\s*(?i:a\s+továbbiakban(?P<joint>\s+együtt)?)\s*(?P<sep>[:-])\s*"
    rf"(?:(?P<modifier>[\w.-]+)\s+)?(?P<name>{SHORT_TOKEN}(?:\. tv)?)\.\s*\)"
)

ACT_RE = re.compile(
    r"(?<!\d)(?P<year>\d{4})\.\s*évi\s+(?P<roman>[IVXLCDM]+)\.\s*törvény\w*",
    re.IGNORECASE,
)
ABBR_DEF_RE = re.compile(
    r"(?P<ending>törvény\w*)\s*\(\s*a továbbiakban(?:\s+együtt)?\s*:\s*(?P<name>[^)]+)\)",
    re.IGNORECASE | re.DOTALL,
)
ABBR_TRIGGER_RE = re.compile(r"továbbiakban", re.IGNORECASE)
SEC_RANGE_RE = re.compile(
    r"(?<![\d:/])(?P<a>(?:\d+:)?\d+(?:/[A-Z])?)\.?\s*-\s*(?P<b>(?:\d+:)?\d+(?:/[A-Z])?)\s*\.\s*§"
)
SEC_AND_RE = re.compile(
    r"(?<![\d:/])(?P<body>(?:(?:\d+:)?\d+(?:/[A-Z])?\.?\s*és\s+(?:a |az |e )?){1,8}(?:\d+:)?\d+(?:/[A-Z])?)\.\s*§"
)
SEC_RE = re.compile(
    r"(?<![\d:/])(?P<s>(?:\d+:)?\d+(?:/[A-Z])?)\s*\.\s*§(?P<suf>-[a-záéíóöőúüű]+)?"
)
E_SEC_RE = re.compile(
    r"(?<![A-Za-zÁÉÍÓÖŐÚÜŰáéíóöőúüű])e\s*§(?P<suf>-[a-záéíóöőúüű]+)?",
    re.IGNORECASE,
)
BEK_RE = re.compile(
    r"\s*(?:(?:és|,)\s+)?(?P<body>\(\d+[a-z]?\)(?:\s*(?:-|és|vagy|,)\s*\(\d+[a-z]?\))*)\s*bekezd\w*",
    re.IGNORECASE,
)
NUM_PONT_ITEM_RE = re.compile(r"(\d+)(?:\s*-\s*(\d+))?")
DOTTED_PONT_RE = re.compile(r"\s*(\d{1,3}\.\d{1,3})\.\s*pont\w*", re.IGNORECASE)
DOTTED_SUBPOINT_RE = re.compile(r"\s*([a-z])\)\s*alpont\w*", re.IGNORECASE)
NUM_PONT_RE = re.compile(
    rf"\s*(?P<body>{NUM_PONT_ITEM_RE.pattern})\s*\.\s*pont\w*",
    re.IGNORECASE,
)
NUM_PONT_SEQUENCE_RE = re.compile(
    rf"\s*(?P<body>(?:{NUM_PONT_ITEM_RE.pattern}\.?\s*(?:,|és\b|vagy\b)\s*(?:a |az )?)+"
    rf"{NUM_PONT_ITEM_RE.pattern})\.\s*pont\w*",
    re.IGNORECASE,
)
# These two-character labels can be single letters of the Hungarian alphabet.
# A matching first character alone does not establish a subpoint hierarchy.
DIGRAPHS = {"cs", "dz", "gy", "ly", "ny", "sz", "ty", "zs"}
# Match comma-led conjunctions between labels on one line. For a single
# letter the longer link must start after a whole label. A suffix such as
# the z) in "(szakasz), valamint a b)" cannot absorb the following b).
POINT_LINK = r"\s*(?:-|és|vagy|,)\s*"
COMMA_LINK = r"[ \t]*,[ \t]+(?:illetve|valamint|továbbá|és|vagy)[ \t]+(?:az?[ \t]+)?"
SINGLE_LINK = rf"(?:{POINT_LINK}|(?<![^\W\d_][a-z]\)){COMMA_LINK})"
ALPONT_RE = re.compile(
    rf"\s*(?P<body>[a-z]{{2}}\)(?:(?:{POINT_LINK}|{COMMA_LINK})[a-z]{{2}}\))*)\s*(?P<kind>alpont|pont)\w*",
    re.IGNORECASE,
)
SIBLING_POINT_RE = re.compile(
    r"[ \t]*(?:,|és\b|vagy\b|valamint\b)[ \t]+(?:az?[ \t]+)?([a-z])\)[ \t]+pont\w*",
    re.IGNORECASE,
)
PONT_RE = re.compile(
    rf"\s*(?P<body>[a-z]\)(?:{SINGLE_LINK}[a-z]\))*)\s*pont\w*",
    re.IGNORECASE,
)
MIXED_PONT_RE = re.compile(
    r"\s*(?P<body>[a-z]{1,2}\)(?:\s*(?:-|és|vagy|,)\s*[a-z]{1,2}\))+)\s*pont\w*",
    re.IGNORECASE,
)
AT_CIKK_RE = re.compile(
    r"Alaptörvény(?:e|ének|ben|ből|től|hez|re|ét|én|nek|beli|t)?\s+"
    r"(?:(?P<paren>[A-Z])\)|(?P<roman>[IVXLCDM]+)\.|(?P<arab>\d+)\.)\s*cikk\w*",
    re.IGNORECASE,
)
FEJEZET_RE = re.compile(
    r"(?P<body>(?:[IVXLCDM]+|\d+)\.?(?:\s*(?:és|-)\s*(?:a |az )?(?:[IVXLCDM]+|\d+)\.?){0,6})\s*Fejezet\w*",
    re.IGNORECASE,
)
# Two nominal list forms in which a later possessive chapter shares an Act.
HU_WORD = r"[a-záéíóöőúüű]+"
ACTION_MODIFIER = rf"{HU_WORD}(?:tt|lt|ban|ben|al|el)"
ACTION_ITEM = rf"(?:{ACTION_MODIFIER}\s+){{0,3}}{HU_WORD}(?:ás|és|vétel)"
ACT_ACTION_LIST_RE = re.compile(rf"szerinti\s+(?:{ACTION_ITEM},\s*){{2,}}")
CHAPTER_PARTICIPLE_RE = re.compile(r"\s+(meghatározott|foglalt)\s+")
ALCIM_RE = re.compile(r"(?<![\d/])(?P<n>\d+(?:/[A-Z])?)\.\s*alcím\w*", re.IGNORECASE)
CIM_RE = re.compile(
    r"(?<![A-Za-zÁÉÍÓÖŐÚÜŰáéíóöőúüű])(?P<n>[IVXLCDM]+|\d+)\.\s*Cím\w*"
)
KONYV_WORD_RE = re.compile(
    r"(?P<word>első|második|harmadik|negyedik|ötödik|hatodik|hetedik|nyolcadik|kilencedik|tizedik)\s+Könyv\w*",
    re.IGNORECASE,
)
KONYV_NUM_RE = re.compile(r"(?P<n>[IVXLCDM]+|\d+)\.\s*Könyv\w*", re.IGNORECASE)
RESZ_WORD_RE = re.compile(
    r"(?P<word>általános|különös|első|második|harmadik|negyedik|ötödik|hatodik|hetedik|nyolcadik|kilencedik|tizedik)\s+Rész\w*",
    re.IGNORECASE,
)
RESZ_NUM_RE = re.compile(r"(?P<n>[IVXLCDM]+|\d+)\.\s*Rész\w*", re.IGNORECASE)
MELL_RE = re.compile(r"(?<!\d)(?P<n>\d+)\.\s*(?:számú\s+)?melléklet\w*", re.IGNORECASE)
ZARO_RANGE_RE = re.compile(r"(?<![\d/])(?P<a>\d+)\s*-\s*(?P<b>\d+)\.\s*pont\w*", re.IGNORECASE)
ZARO_ONE_RE = re.compile(r"(?<![\d/])(?P<n>\d+)\.\s*pont\w*", re.IGNORECASE)
E_TORVENY_RE = re.compile(r"e\s+törvény\w*", re.IGNORECASE)
ELOZO_RE = re.compile(r"előző\s*§", re.IGNORECASE)
KOV_RE = re.compile(r"következő\s*§", re.IGNORECASE)
QUOTED_RE = re.compile(r"hiteles\s+\S+\s+nyelvű\s+szövege", re.IGNORECASE)
# A section that prints a treaty, convention or protocol is not the Act's own structure.
TREATY_INTRO_RE = re.compile(
    r"hiteles\s+\S+\s+nyelvű\s+szövege"
    r"|hivatalos\s+fordít\w*"
    r"|(?:egyezmény|szerződés|jegyzőkönyv)\w*\s+szövege",
    re.IGNORECASE,
)
# `## Melléklet a ... törvényhez`, `## 2. számú melléklet`: an annex printed inside a section file.
ANNEX_HEADING_RE = re.compile(r"^(?:\d+\.\s*(?:számú\s+)?)?melléklet\w*", re.IGNORECASE)
TITLE_CAP = 80
ACT_TITLE_CAP = 200
KEY_CAP = 480
FIELD_CAP = 180
STRUCT_RE = re.compile(
    r"^(?:(?P<lead>(?:[IVXLCDM]+|\d+(?:/[A-Z])?)\.)\s*)?"
    r"(?:(?P<word>általános|különös|első|második|harmadik|negyedik|ötödik|hatodik|hetedik|nyolcadik|kilencedik|tizedik)\s+)?"
    r"(?P<kind>könyv|rész|alcím|fejezet|cím)\b"
    r"(?P<title>.*)$",
    re.IGNORECASE,
)
KIND_NAME = {
    "könyv": "konyv",
    "rész": "resz",
    "alcím": "alcim",
    "fejezet": "fejezet",
    "cím": "cim",
}
SEC_LINE_RE = re.compile(
    r"^(?:#{1,6}\s*)?(?:(?P<book>\d+)\s*:\s*)?(?P<num>\d+)(?:\s*/\s*(?P<suf>[A-Z]))?\s*\.\s*§(?P<rest>.*)$"
)
CIKK_LINE_RE = re.compile(
    r"^(?:#{1,6}\s*)?(?:(?P<paren>[A-Z])\)|(?P<roman>[IVXLCDM]+)\.|(?P<arab>\d+)\.)\s*cikk\b\s*(?P<rest>.*)$"
)
HEADING_RE = re.compile(r"^#{1,6}\s+(?P<body>.+?)\s*$")
BEK_LINE_RE = re.compile(r"^\((\d+[a-z]?)\)\s*(.*)$", re.IGNORECASE)
EMBEDDED_ARTICLE_LINE_RE = re.compile(
    r"(?P<cikk>\d+|[IVXLCDM]+)\.\s*cikk(?:hez)?|article\s+(?P<article>\d+|[IVXLCDM]+)",
    re.IGNORECASE,
)
ALPONT_LINE_RE = re.compile(r"^([a-z]{2})\)\s*(.*)$", re.IGNORECASE)
PONT_LINE_RE = re.compile(r"^([a-z])\)\s*(.*)$", re.IGNORECASE)
NUM_LINE_RE = re.compile(r"^(\d+)\.\s+(\S.*)$")
DEFINITION_POINT_RE = re.compile(r"(\d+)\.(?:\s+(.*))?")
DOTTED_LINE_RE = re.compile(r"^(\d+)\.(\d+)\.(?:\s+(.*))?$")
NUMBERED_HEADING_OR_YEAR_RE = re.compile(
    r"\d+\.\s+(?:cím$|melléklet\b)|\d{4}\.\s+évi\b", re.IGNORECASE,
)
ZARO_LINE_RE = re.compile(r"^(\d+)\.\s*$")
TITLE_RE = re.compile(r"^\s*\[([^\]]*)\]\s*(.*)$")
NOTE_RE = re.compile(r"\[[^\]]*\]", re.DOTALL)
DEKRET_RE = re.compile(
    r"\d+/\d{4}(?:/[A-Z]{2})?|\bKorm\.\s*rendelet\w*|\bkormányrendelet\w*|\bminiszteri\s+rendelet\w*|\birányelv\w*|\bEUMSz\b",
    re.IGNORECASE,
)
# A decree citation is outside this Act snapshot only when its exact name
# directly introduces a section group. This does not carry over a decree
# across a later, separately written § citation.
KORM_RENDELET_PREFIX_RE = re.compile(
    r"(?<!\w)Korm\.\s+rendelet\s+(?=\d)",
    re.IGNORECASE,
)

# Tokens in a section's list of paragraph, point and subpoint labels. Ordinary
# words, instrument names, sentence endings and newlines terminate recognition.
DECREE_LABEL_TOKEN_RE = re.compile(
    r"[ \t]+|\(\d+[a-z]?\)|[a-z]{1,2}\)|\d+\.?|[-,]|"
    r"(?:bekezdés(?:e)?|(?:al)?pont(?:ja)?|és|vagy|illetve|valamint|az?)\b",
    re.IGNORECASE,
)
DECREE_QUALIFIER_RE = re.compile(r"\bszerinti\b", re.IGNORECASE)
DECREE_NEXT_RE = re.compile(r"[ \t]*,[ \t]*(?:(?:az|a)[ \t]+)?", re.IGNORECASE)


def coordinated_decree_sections(text: str, direct: dict[int, int]) -> list[tuple[int, int, str]]:
    """Spans of two or more consecutive § groups each qualified by 'szerinti'."""
    spans = []
    for start in direct:
        group = []
        section = SEC_RE.match(text, start)
        while section:
            index = section.end()
            while token := DECREE_LABEL_TOKEN_RE.match(text, index):
                index = token.end()
            qualifier = DECREE_QUALIFIER_RE.match(text, index)
            if not qualifier:
                break
            group.append((section.start(), qualifier.end(), section["s"]))
            separator = DECREE_NEXT_RE.match(text, qualifier.end())
            section = SEC_RE.match(text, separator.end()) if separator else None
        if len(group) >= 2:
            spans.extend(group)
    return spans


@dataclass
class Prov:
    key: str
    kind: str
    parent: str
    vacant: bool
    quoted: bool
    text: str
    label: str = ""


@dataclass
class RawRef:
    site: str
    target_act: str
    target: str
    raw: str
    quoted: bool = False


@dataclass
class Act:
    key: str
    title: str
    year: int
    roman: str
    edition_date: str
    edition_njt: str
    amended_by: str
    njt_url: str
    path: str
    provs: list[Prov] = field(default_factory=list)
    refs: list[RawRef] = field(default_factory=list)


def operative_text(text: str) -> str:
    return NOTE_RE.sub("", text).strip()


def normalize(text: str) -> str:
    return (
        text.replace("\u2005", " ")
        .replace("\u2009", " ")
        .replace("\u200a", " ")
        .replace("\u00a0", " ")
        .replace("\u202f", " ")
        .replace("\u2013", "-")
        .replace("\u2014", "-")
        .replace("\u2212", "-")
    )


def parse_roman(token: str) -> int | None:
    token = token.upper()
    if not token or any(ch not in ROMAN_VALUES for ch in token):
        return None
    total = 0
    prev = 0
    for ch in reversed(token):
        value = ROMAN_VALUES[ch]
        if value < prev:
            total -= value
        else:
            total += value
            prev = value
    if total <= 0:
        return None
    return total


def roman_of(token: str) -> str | None:
    if parse_roman(token) is None:
        return None
    return token.upper()


def sec_label(book: str | None, num: str, suf: str | None) -> str:
    base = f"{book}:{num}" if book else str(num)
    if suf:
        base += "/" + suf.upper()
    return base


def parse_sec_label(label: str) -> tuple[int, int, str] | None:
    match = re.match(r"^(?:(\d+):)?(\d+)(?:/([A-Z]))?$", label)
    if not match:
        return None
    return (int(match.group(1) or 0), int(match.group(2)), match.group(3) or "")


def format_sec(book: int, num: int, suf: str) -> str:
    base = f"{book}:{num}" if book else str(num)
    if suf:
        base += "/" + suf
    return base


def expand_plain_range(left: str, right: str) -> list[str] | None:
    a = parse_sec_label(left)
    b = parse_sec_label(right)
    if a is None or b is None:
        return None
    if a[0] != b[0] or a[2] or b[2]:
        return None
    if b[1] < a[1] or b[1] - a[1] > 40:
        return None
    return [format_sec(a[0], n, "") for n in range(a[1], b[1] + 1)]


def expand_letters(body: str, width: int) -> list[str]:
    """Expand each range independently, preserving first mention order."""
    labels: list[str] = []
    for item in re.split(r",|és|vagy", body.lower()):
        ends = re.findall(rf"([a-z]{{{width}}})\)", item)
        if len(ends) == 2 and "-" in item:
            left, right = ends
            start, end = ord(left[-1]), ord(right[-1])
            if left[:-1] == right[:-1] and 0 <= end - start <= 20:
                labels.extend(left[:-1] + chr(code) for code in range(start, end + 1))
                continue
        labels.extend(ends)
    return list(dict.fromkeys(labels))


def mixed_letters(body: str) -> list[str]:
    """Recognize a series of sibling subpoints among single-letter points."""
    labels = []
    for part in re.split(r",|és|vagy", body.lower()):
        ends = re.findall(r"([a-z]{1,2})\)", part)
        if not ends or len(ends) > 2 or len({label[:-1] for label in ends}) != 1:
            return []
        labels.extend(expand_letters(part, len(ends[0])))
    labels = list(dict.fromkeys(labels))
    children = [label for label in labels if len(label) == 2]
    # Require two distinct children of one parent and at least one separate point.
    if (len(children) < 2 or len(children) == len(labels) or len({c[0] for c in children}) != 1
            or any(c in DIGRAPHS for c in children)):
        return []
    return labels


def expand_bekezdes(body: str) -> list[str]:
    labels = list(re.finditer(r"\((\d+[a-z]?)\)", body, flags=re.IGNORECASE))
    out: list[str] = []
    for index, label in enumerate(labels):
        value = label.group(1)
        out.append(value)
        if index + 1 == len(labels):
            continue
        following = labels[index + 1]
        between = body[label.end() : following.start()]
        if not re.fullmatch(r"\s*-\s*", between):
            continue
        left, right = value, following.group(1)
        if not left.isdigit() or not right.isdigit():
            continue
        start, end = int(left), int(right)
        if 0 < end - start <= 20:
            out.extend(str(number) for number in range(start + 1, end))
    return out


def join_target(sec: str, bek: str | None, num: str | None, letter: str | None, alpont: str | None) -> str:
    key = f"{sec}/({bek})" if bek else sec
    if num:
        key = f"{key}/n:{num}"
    if letter:
        key = f"{key}/{letter}"
    if alpont:
        key = f"{key}/{alpont}"
    return key


def explicit_children(text: str, index: int, parent: str) -> tuple[list[str], int]:
    child = ALPONT_RE.match(text, index)
    if child and child["kind"].lower() == "alpont":
        labels = expand_letters(child["body"], 2)
        if labels and all(label.startswith(parent) for label in labels):
            return labels, child.end()
    return [], index


def parse_tail(text: str, index: int) -> tuple[list[str], list[str], list[str], list[str], int]:
    beks: list[str] = []
    nums: list[str] = []
    letters: list[str] = []
    alponts: list[str] = []
    match = BEK_RE.match(text, index)
    if match:
        beks = expand_bekezdes(match.group("body"))
        index = match.end()
    dotted = DOTTED_PONT_RE.match(text, index)
    if dotted:
        subpoint = DOTTED_SUBPOINT_RE.match(text, dotted.end())
        if subpoint:
            return beks, [dotted[1]], [subpoint[1].lower()], [], subpoint.end()
        return beks, [dotted[1]], [], [], dotted.end()
    match = NUM_PONT_SEQUENCE_RE.match(text, index) or NUM_PONT_RE.match(text, index)
    if match:
        for first, last in NUM_PONT_ITEM_RE.findall(match.group("body")):
            if not last:
                nums.append(first)
            elif 0 <= int(last) - int(first) <= 30:
                nums.extend(str(n) for n in range(int(first), int(last) + 1))
            else:
                nums.extend((first, last))
        index = match.end()
    match = ALPONT_RE.match(text, index)
    if match and re.match(r"\s*[a-z]{2}\)", match.group(0), re.IGNORECASE):
        alponts = expand_letters(match.group("body"), 2)
        index = match.end()
    else:
        match = PONT_RE.match(text, index)
        if match:
            letters = expand_letters(match.group("body"), 1)
            index = match.end()
            # Avoid a cross product of multiple parents and children. Only
            # take a subpoint list that explicitly names the single parent.
            if len(beks) == 1 and not nums and len(match["body"]) == 2:
                alponts, index = explicit_children(text, index, letters[0])
        elif not nums and (mixed := MIXED_PONT_RE.match(text, index)):
            letters = mixed_letters(mixed["body"])
            if letters:
                index = mixed.end()
    return beks, nums, letters, alponts, index


def targets_from_parts(
    sec: str, beks: list[str], nums: list[str], letters: list[str], alponts: list[str]
) -> list[str]:
    if not beks and not nums and not letters and not alponts:
        return [sec]
    out: list[str] = []
    for bek in beks or [None]:
        for num in nums or [None]:
            for letter in letters or [None]:
                for alpont in alponts or [None]:
                    out.append(join_target(sec, bek, num, letter, alpont))
    return out


def paragraph_group(text: str, index: int, sec: str | None = None) -> tuple[list[str], int]:
    """Read one group, optionally computing targets for the given section."""
    beks, nums, letters, alponts, end = parse_tail(text, index)
    targets = targets_from_parts(sec, beks, nums, letters, alponts) if sec and end > index else []
    # In a list like a) pont ab) alpontja és b) pont bc) alpontja,
    # only the paragraph carries over. Each parent has its own children.
    if letters and alponts:
        while sibling := SIBLING_POINT_RE.match(text, end):
            parent = sibling[1].lower()
            labels, after = explicit_children(text, sibling.end(), parent)
            if not labels or "\n" in text[end:after]:
                break
            if sec:
                targets.extend(join_target(sec, beks[0], None, parent, child) for child in labels)
            end = after
    return targets, end


def snippet(text: str, start: int, end: int) -> str:
    raw = re.sub(r"\s+", " ", text[max(0, start) : min(len(text), end)]).strip()
    return raw[:180]


@lru_cache(maxsize=32)
def abbrev_matcher(keys: tuple[str, ...]) -> tuple[tuple[str, ...], re.Pattern[str]]:
    """Reuse the ordered names and regex. Look up their current values at each call."""
    names = tuple(sorted(keys, key=len, reverse=True))
    pattern = re.compile(
        r"(?<![A-Za-zÁÉÍÓÖŐÚÜŰáéíóöőúüű])(?:"
        + "|".join(re.escape(name) for name in names)
        + r")\.(?![A-Za-zÁÉÍÓÖŐÚÜŰáéíóöőúüű])"
    )
    return names, pattern


def last_act_in(window: str, current: str, abbrev: dict[str, str], fallback: str | None = None) -> str:
    """`current` is the host Act (`e törvény`). `fallback` is an Act named in a parent chapeau."""
    candidates: list[tuple[int, str]] = []
    for match in ACT_RE.finditer(window):
        roman = roman_of(match.group("roman"))
        if not roman:
            continue
        # "the Be. XCIX. Fejezete ... a 82. §" names the Act for the chapter, not for 82.
        between = window[match.end():]
        if re.search(r"Fejezet|Könyv|melléklet|\bCím|\bRész|cikk", between, re.IGNORECASE):
            continue
        candidates.append((match.end(), f"{match.group('year')}-{roman}"))
    for match in E_TORVENY_RE.finditer(window):
        candidates.append((match.end(), current))
    if abbrev:
        names, pattern = abbrev_matcher(tuple(abbrev))
        for match in pattern.finditer(window):
            between = window[match.end():]
            if re.search(r"Fejezet|Könyv|melléklet|\bCím|\bRész|cikk", between, re.IGNORECASE):
                continue
            for name in names:
                if window[match.start() : match.start() + len(name)] == name:
                    candidates.append((match.end(), abbrev[name]))
                    break
    if not candidates:
        return current if fallback is None else fallback
    candidates.sort(key=lambda item: item[0])
    return candidates[-1][1]


def listed_chapter_act(text: str, chapter: re.Match[str]) -> str | None:
    """Recognize a possessive chapter that continues a named Act's nominal list."""
    participle = CHAPTER_PARTICIPLE_RE.match(text, chapter.end())
    if not chapter.group().lower().endswith("fejezetében") or not participle:
        return None
    names = list(ACT_RE.finditer(text, 0, chapter.start()))
    if not names:
        return None
    named = names[-1]
    if not named.group().lower().endswith("törvény"):
        return None
    between = text[named.end():chapter.start()].strip()
    if not ACT_ACTION_LIST_RE.fullmatch(between):
        # Parallel items: both chapters qualify the same noun with the same participle.
        first = FEJEZET_RE.match(between)
        if not first or not first.group().lower().endswith("fejezetében"):
            return None
        modifier = participle.group(1)
        item = re.fullmatch(rf"\s+{modifier}\s+(?:{HU_WORD}\s+){{0,3}}({HU_WORD}),", between[first.end():])
        if not item or not re.match(rf"(?:{HU_WORD}\s+){{0,3}}{item.group(1)}\b", text[participle.end():]):
            return None
    return f"{named.group('year')}-{named.group('roman').upper()}"


def heading_number(text: str) -> str:
    """Number or ordinal label of a heading. Empty when the line has none.

    The label is never the line itself. A sentence that merely contains
    "könyv" or "rész" (törvénykönyv, üzletrész, "e rész") is not a heading.
    """
    word = re.search(
        r"általános|különös|első|második|harmadik|negyedik|ötödik|hatodik|hetedik|nyolcadik|kilencedik|tizedik",
        text,
        re.IGNORECASE,
    )
    if word:
        token = word.group(0).upper()
        if token in {"ÁLTALÁNOS", "KÜLÖNÖS"}:
            return token
        if token in ORDINAL_WORDS:
            return ORDINAL_WORDS[token]
    match = re.search(r"([IVXLCDM]+|\d+)", text)
    if not match:
        return ""
    token = match.group(1)
    if token.isdigit():
        return token
    return roman_of(token) or ""


def looks_like_sentence(text: str) -> bool:
    """Operative prose, as opposed to a heading label, a short title, or a citation.

    A citation may list many points (`a), b) és c) pontja`) and still not be a sentence.
    """
    folded = re.sub(r"\s+", " ", text).strip()
    if not folded:
        return False
    if re.match(r"^\([a-z]{1,4}\)|\([ivx]{1,4}\)", folded, re.IGNORECASE):
        return True
    citation = bool(
        re.search(
            r"§|\bbekezd\w*|\bpont\w*|\bfejezet\w*|\bcikk\w*|\bmelléklet\w*|\bkönvy\b|\balcím\w*",
            folded,
            re.IGNORECASE,
        )
    )
    if ";" in folded and not citation:
        return True
    # "Tárgykijelölés. A Felek" is a sentence. "I. CÍM", "i. Rész" and "li. Részt" are not.
    if re.search(r"[a-záéíóöőúüű]{4,}[.!?]\s+[A-ZÁÉÍÓÖŐÚÜŰ]", folded):
        return True
    words = folded.split()
    if not citation and len(words) >= 12:
        return True
    if re.search(r"\bhogy\b", folded, re.IGNORECASE) and len(words) >= 6 and not citation:
        return True
    return False


LIST_DEFINITION_RE = re.compile(r"^[^:]{1,60}:\s")
LIST_LOWER_START_RE = re.compile(r"^[a-záéíóöőúüű]")
HOGY_RE = re.compile(r"\bhogy\b", re.IGNORECASE)


def reads_as_list_item(title: str) -> bool:
    """A numbered line that is a point of a list, not the title of an alcím.

    An alcím title starts with a capital letter (`12. Az eljárás`). These are
    list items: a line that defines a term (`12. fogalom: ...`), a line that
    ends in a colon and opens a list (`2. Név:`), and a point that starts in
    lowercase (`3. a ...`), which includes a heading that names an Act by its
    year (`1997. évi ...`). A single lowercase word (`1. alfejezet`) is a label
    and stays.
    """
    folded = re.sub(r"\s+", " ", title).strip()
    if not folded:
        return False
    if folded.endswith(":") or LIST_DEFINITION_RE.match(folded):
        return True
    return bool(LIST_LOWER_START_RE.match(folded)) and " " in folded


def reads_as_paragraph(title: str) -> bool:
    """A numbered line that is a sentence: it ends in a full stop or carries `hogy`.

    The numbered paragraphs of a treaty printed in an Act look like this. A
    heading has no full stop. Test the whole line: a title cut at TITLE_CAP can
    end in the full stop of `2000. évi CXXVIII.` and still be a heading.
    """
    folded = re.sub(r"\s+", " ", title).strip()
    return folded.endswith(".") or bool(HOGY_RE.search(folded))


def cap_text(text: str, limit: int) -> str:
    text = re.sub(r"\s+", " ", text).strip()
    if len(text) <= limit:
        return text
    cut = text[: limit - 1].rstrip()
    if " " in cut:
        cut = cut.rsplit(" ", 1)[0]
    if not cut:
        cut = text[: limit - 1].rstrip()
    return (cut + "…") if len(cut) < len(text) else cut


def clean_title(text: str) -> str:
    """A heading title: at most TITLE_CAP characters, and not a sentence."""
    text = re.sub(r"\s+", " ", text).strip(" \t.:-")
    if not text or looks_like_sentence(text):
        return ""
    if len(text) > TITLE_CAP:
        text = cap_text(text, TITLE_CAP)
        text = text.rstrip("…").strip()
        if not text or looks_like_sentence(text):
            return ""
    return text


def classify_heading(body: str) -> tuple[str, str, str]:
    """Return (kind, number, title).

    kind is konyv, resz, cim, fejezet, alcim, part, name, or aside.
    aside is treaty or article text that must not become a provision key.
    The number is the heading's own label. The title is a short name, or empty.
    """
    text = re.sub(r"\s+", " ", body).strip()
    if not text:
        return ("aside", "", "")
    match = STRUCT_RE.match(text)
    if match and match.group("kind"):
        kind = KIND_NAME[match.group("kind").lower()]
        number = ""
        if match.group("word"):
            number = heading_number(match.group("word"))
        elif match.group("lead"):
            token = match.group("lead").strip().rstrip(".").strip()
            if re.fullmatch(r"\d+(?:/[A-Z])?", token, re.IGNORECASE):
                number = token.upper()
            else:
                number = roman_of(token) or ""
        if not number:
            return ("aside", "", "")
        return (kind, number, clean_title(match.group("title") or ""))
    if looks_like_sentence(text):
        return ("aside", "", "")
    numbered = re.match(r"^(\d+(?:/[A-Z])?)\.\s+(\S.*)$", text)
    if numbered:
        if reads_as_list_item(numbered.group(2)) or reads_as_paragraph(numbered.group(2)):
            return ("aside", "", "")
        title = clean_title(numbered.group(2))
        if not title:
            return ("aside", "", "")
        return ("alcim", numbered.group(1).upper(), title)
    if text.upper() == text:
        label = clean_title(text)
        if label:
            return ("part", label, "")
        return ("aside", "", "")
    return ("name", text, "")


def file_sort_key(path: Path) -> tuple:
    name = path.name
    if name in {"preambulum.md", "nemzeti-hitvallas.md"}:
        return (0, 0, 0, "")
    if name == "zaro-rendelkezesek.md":
        return (9, 0, 0, "")
    if name.startswith("melleklet"):
        return (8, 0, 0, name)
    match = re.match(r"(\d+)-(\d+)-([a-z]+)-paragrafus\.md$", name)
    if match:
        return (1, int(match.group(1)), int(match.group(2)), match.group(3))
    match = re.match(r"(\d+)-(\d+)-paragrafus\.md$", name)
    if match:
        return (1, int(match.group(1)), int(match.group(2)), "")
    match = re.match(r"(\d+)-([a-z]+)-paragrafus\.md$", name)
    if match:
        return (1, 0, int(match.group(1)), match.group(2))
    match = re.match(r"(\d+)-paragrafus\.md$", name)
    if match:
        return (1, 0, int(match.group(1)), "")
    match = re.match(r"cikk-(\d+)\.md$", name)
    if match:
        return (4, int(match.group(1)), 0, "")
    match = re.match(r"cikk-([A-Z]+)\.md$", name)
    if match:
        token = match.group(1)
        if parse_roman(token) and not (len(token) == 1 and token not in {"I", "V", "X", "L", "C", "D", "M"}):
            # Single letters that are also roman (I, V, X, ...) are ordered later
            # by the article token inside the file. Filename order is only a first pass.
            return (3, parse_roman(token) or 0, 0, "")
        return (2, token, 0, "")
    return (5, 0, 0, name)


def article_sort_key(label: str) -> tuple:
    if label == "hitvallas":
        return (0, 0, "")
    if label.startswith("paren:"):
        return (1, 0, label[6:])
    if label.startswith("roman:"):
        return (2, parse_roman(label[6:]) or 0, "")
    if label.startswith("arab:"):
        return (3, int(label[5:]), "")
    if label == "zaro-file":
        return (4, 0, "")
    parsed = parse_sec_label(label)
    if parsed:
        return (1, parsed[0], parsed[1], parsed[2])
    if label.startswith("zaro:"):
        return (4, int(label[5:] or 0), "")
    return (6, 0, label)


def _treaty_intro(text: str) -> bool:
    return bool(TREATY_INTRO_RE.search(text) or QUOTED_RE.search(text))


def dotted_run_end(lines: list[str], start: int, body: list[str]) -> int:
    """Keep Markdown rows n.1, n.2, ... only between points n and n+1."""
    previous = next((line.strip() for line in reversed(body) if line.strip()), "")
    parent = NUM_LINE_RE.match(previous)
    if not parent or NUMBERED_HEADING_OR_YEAR_RE.match(previous):
        return start
    expected = 1
    for index in range(start, len(lines)):
        text = lines[index].strip()
        if not text:
            continue
        heading = HEADING_RE.match(text)
        if not heading:
            sibling = NUM_LINE_RE.match(text)
            if (expected > 2 and sibling and int(sibling[1]) == int(parent[1]) + 1
                    and not SEC_LINE_RE.match(text) and not NUMBERED_HEADING_OR_YEAR_RE.match(text)):
                return index
            break
        row = DOTTED_LINE_RE.match(heading["body"])
        if not row or row[1] != parent[1] or row[2] != str(expected):
            break
        expected += 1
    return start


def read_units(text: str, zaro: bool) -> list[dict]:
    pending: list[str] = []
    current: dict | None = None
    units: list[dict] = []
    # Once a section prints a treaty, later headings in that file are the
    # treaty's own articles, not Könyv / Rész / Cím / Fejezet of the Act.
    bury = False
    # An annex printed after the last § of a file is not split into
    # provisions, the same as a melleklet-N.md file. Its numbered rows are
    # not alcím headings. A later § or cikk line ends it.
    annex = False

    def close() -> None:
        nonlocal current, bury
        if current is not None:
            units.append(current)
            current = None
        bury = False

    lines = normalize(text).splitlines()
    dotted_end = 0
    for index, line in enumerate(lines):
        stripped = line.strip()
        if annex:
            if not (stripped and (SEC_LINE_RE.match(stripped) or CIKK_LINE_RE.match(stripped))):
                continue
            annex = False
        if bury and current is not None and not (stripped and SEC_LINE_RE.match(stripped)):
            current["lines"].append(stripped if stripped else line)
            continue
        if bury and stripped and SEC_LINE_RE.match(stripped):
            bury = False
        heading = HEADING_RE.match(stripped)
        if heading and current and current["kind"] == "section" and DOTTED_LINE_RE.match(heading["body"]):
            if index >= dotted_end:
                dotted_end = dotted_run_end(lines, index, current["lines"])
            if index < dotted_end:
                current["lines"].append(heading["body"])
                continue
        if heading and "§" not in heading.group("body") and not CIKK_LINE_RE.match(stripped):
            close()
            if ANNEX_HEADING_RE.match(heading.group("body").strip()):
                annex = True
                continue
            pending.append(heading.group("body").strip())
            continue
        sec = SEC_LINE_RE.match(stripped)
        if sec:
            close()
            rest = sec.group("rest") or ""
            title = TITLE_RE.match(rest)
            title_text = ""
            if title:
                title_text = title.group(1).strip()
                rest = title.group(2)
            current = {
                "headings": pending,
                "kind": "section",
                "label": sec_label(sec.group("book"), sec.group("num"), sec.group("suf")),
                "title": title_text,
                "lines": [rest] if rest.strip() else [],
                "quoted": False,
            }
            blob = f"{title_text} {rest}".strip()
            if _treaty_intro(blob):
                current["quoted"] = True
                bury = True
            pending = []
            continue
        cikk = CIKK_LINE_RE.match(stripped)
        if cikk:
            close()
            if cikk.group("paren"):
                label = "paren:" + cikk.group("paren")
            elif cikk.group("roman"):
                label = "roman:" + cikk.group("roman").upper()
            else:
                label = "arab:" + cikk.group("arab")
            rest = (cikk.group("rest") or "").strip()
            current = {
                "headings": pending,
                "kind": "cikk",
                "label": label,
                "title": "",
                "lines": [rest] if rest else [],
                "quoted": False,
            }
            if _treaty_intro(rest):
                current["quoted"] = True
                bury = True
            pending = []
            continue
        if zaro and ZARO_LINE_RE.match(stripped):
            close()
            current = {
                "headings": pending,
                "kind": "zaro",
                "label": "zaro:" + ZARO_LINE_RE.match(stripped).group(1),
                "title": "",
                "lines": [],
                "quoted": False,
            }
            pending = []
            continue
        if current is not None and _treaty_intro(stripped):
            current["quoted"] = True
            bury = True
            current["lines"].append(stripped)
            continue
        if current is not None:
            current["lines"].append(line)
        elif stripped:
            pending.append(stripped)
    close()
    # A Könyv or Fejezet printed after the last § of a file still names the
    # provisions in the following files. Dropping it glued those provisions
    # to the previous book.
    if pending:
        units.append(
            {
                "headings": pending,
                "kind": "headings",
                "label": "",
                "title": "",
                "lines": [],
                "quoted": False,
            }
        )
    return units


def to_roman(number: int) -> str:
    values = [
        (1000, "M"), (900, "CM"), (500, "D"), (400, "CD"),
        (100, "C"), (90, "XC"), (50, "L"), (40, "XL"),
        (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I"),
    ]
    out: list[str] = []
    for value, glyph in values:
        while number >= value:
            out.append(glyph)
            number -= value
    return "".join(out)


def expand_heading_tokens(body: str) -> list[str]:
    tokens = re.findall(r"[IVXLCDM]+|\d+", body)
    if "-" in body and len(tokens) == 2:
        left, right = tokens
        if left.isdigit() and right.isdigit():
            start, end = int(left), int(right)
            if 0 <= end - start <= 30:
                return [str(n) for n in range(start, end + 1)]
        start_r, end_r = parse_roman(left), parse_roman(right)
        if start_r and end_r and 0 <= end_r - start_r <= 30:
            return [to_roman(n) for n in range(start_r, end_r + 1)]
    return [roman_of(token) or token for token in tokens]


def _assign_level(state: dict[str, str], kind: str, number: str, title: str) -> None:
    previous = state.get(kind, "")
    prev_num = previous.split(" ", 1)[0] if previous else ""
    if title:
        label = f"{number} {title}"
    elif prev_num == number and " " in previous:
        label = previous
    else:
        label = number
    state[kind] = label
    if kind == "konyv":
        for child in ("resz", "part", "cim", "fejezet", "alcim"):
            state.pop(child, None)
    elif kind == "resz":
        for child in ("part", "cim", "fejezet", "alcim"):
            state.pop(child, None)
    elif kind == "part":
        for child in ("cim", "fejezet", "alcim"):
            state.pop(child, None)
    elif kind == "cim":
        for child in ("fejezet", "alcim"):
            state.pop(child, None)
    elif kind == "fejezet":
        state.pop("alcim", None)


def apply_headings(state: dict[str, str], headings: list[str]) -> None:
    classified = [classify_heading(heading) for heading in headings]
    index = 0
    while index < len(classified):
        kind, number, title = classified[index]
        if kind in {"aside", "name"}:
            index += 1
            continue
        if kind in {"konyv", "resz", "cim", "fejezet", "alcim"}:
            if not title and index + 1 < len(classified):
                next_kind, next_text, _next_title = classified[index + 1]
                if next_kind in {"name", "part"}:
                    candidate = clean_title(next_text)
                    if candidate:
                        title = candidate
                        index += 1
            _assign_level(state, kind, number, title)
            index += 1
            continue
        if kind == "part":
            _assign_level(state, "part", number, "")
        index += 1


def structural_provs(state: dict[str, str], parent_act: str) -> list[Prov]:
    """Path keys, so Fejezet I of two books stays two provisions."""
    provs: list[Prov] = []
    parent = parent_act
    path = ""
    for kind in ("konyv", "resz", "part", "cim", "fejezet", "alcim"):
        if kind not in state:
            continue
        number = state[kind]
        key = f"{path}/{kind}:{number}" if path else f"{kind}:{number}"
        path = key
        provs.append(Prov(key=key, kind=kind, parent=parent, vacant=False, quoted=False, text="", label=number))
        parent = key
    return provs


def numbered_point_paragraphs(lines: list[str]) -> set[str]:
    """Keep unique paragraph labels, unless the body has its own sequence of article headings."""
    paragraphs: Counter[str] = Counter()
    first_article: dict[str, int] = {}
    for line in lines:
        stripped = line.strip()
        paragraph = BEK_LINE_RE.match(stripped)
        if paragraph:
            paragraphs[paragraph.group(1).lower()] += 1
            continue
        article = EMBEDDED_ARTICLE_LINE_RE.fullmatch(stripped)
        if article:
            style = article.lastgroup
            label = article[style]
            number = int(label) if label.isdecimal() else parse_roman(label)
            if number is not None and first_article.setdefault(style, number) != number:
                return set()
    return {label for label, count in paragraphs.items() if count == 1}


def decimal_parents(lines: list[str]) -> set[str]:
    """Accept decimal runs inside one unbroken top-level list of 1, 2, ... ."""
    number = 0
    siblings = 0
    valid = set()
    for raw in lines:
        line = raw.strip()
        if not line:
            continue
        if BEK_LINE_RE.match(line) or EMBEDDED_ARTICLE_LINE_RE.fullmatch(line):
            return set()
        integer = DEFINITION_POINT_RE.fullmatch(line)
        if integer:
            if (integer[1] != str(number + 1) or "§" in line[:8]
                    or NUMBERED_HEADING_OR_YEAR_RE.match(line)):
                return set()
            if siblings >= 2:
                valid.add(str(number))
            number += 1
            siblings = 0
            continue
        if re.match(r"^\d+\.\d", line):
            row = DOTTED_LINE_RE.match(line)
            if row and number and siblings >= 0 and row[1] == str(number) and row[2] == str(siblings + 1):
                siblings += 1
            else:
                # Leave the whole group alone on a gap, duplicate or deeper hierarchy.
                siblings = -1
    # A following integer sibling confirms the end of each run.
    return valid


def body_provs(sec: str, lines: list[str], quoted: bool) -> tuple[list[Prov], str]:
    intro: list[str] = []
    children: list[tuple[str, str, str, list[str]]] = []
    current: tuple[str, str, str, list[str]] | None = None
    bek = ""
    pont = ""
    numbered_parent = sec
    current_number = ""
    numeric_point = ""
    dotted = set()
    if not quoted and parse_sec_label(sec) is not None and any(DOTTED_LINE_RE.match(s.strip()) for s in lines):
        dotted = decimal_parents(lines)
    unique_paragraphs = numbered_point_paragraphs(lines) if not quoted and parse_sec_label(sec) is not None else set()

    def close_child() -> None:
        nonlocal current
        if current is not None:
            children.append(current)
            current = None

    for line in lines:
        stripped = line.strip()
        if not stripped:
            if current is not None:
                current[3].append("")
            else:
                intro.append("")
            continue
        bek_m = BEK_LINE_RE.match(stripped)
        al_m = ALPONT_LINE_RE.match(stripped)
        pont_m = PONT_LINE_RE.match(stripped)
        if dotted:
            num_m = DEFINITION_POINT_RE.fullmatch(stripped)
        else:
            num_m = NUM_LINE_RE.match(stripped) if "§" not in stripped[:8] else None
        # A leading year in a fully qualified Act citation belongs to the text.
        if num_m and ACT_RE.match(stripped):
            num_m = None
        if bek_m:
            close_child()
            current_number = ""
            bek = bek_m.group(1)
            pont = ""
            paragraph_key = f"{sec}/({bek})"
            numbered_parent = paragraph_key if bek.lower() in unique_paragraphs else sec
            current = (paragraph_key, "bekezdes", bek, [bek_m.group(2)])
            continue
        if dotted and current_number:
            decimal = DOTTED_LINE_RE.match(stripped)
            if decimal and current_number in dotted and decimal[1] == current_number:
                close_child()
                label = f"{current_number}.{decimal[2]}"
                numeric_point = label
                pont = ""
                current = (f"{numbered_parent}/n:{label}", "pont", label, [decimal[3] or ""])
                continue
            if re.match(r"^\d+\.\d", stripped):
                numeric_point = ""
                pont = ""
        if al_m and pont:
            close_child()
            letter = al_m.group(1).lower()
            parent = f"{sec}/({bek})/{pont}" if bek else f"{sec}/{pont}"
            if dotted and numeric_point:
                parent = f"{numbered_parent}/n:{numeric_point}/{pont}"
            key = f"{parent}/{letter}"
            current = (key, "alpont", letter, [al_m.group(2)])
            continue
        if pont_m:
            close_child()
            pont = pont_m.group(1).lower()
            key = f"{sec}/({bek})/{pont}" if bek else f"{sec}/{pont}"
            if dotted and numeric_point:
                key = f"{numbered_parent}/n:{numeric_point}/{pont}"
            current = (key, "pont", pont, [pont_m.group(2)])
            continue
        if num_m:
            close_child()
            # Only a verified definition list scopes letters under the numbered row.
            bek = ""
            pont = ""
            number = num_m.group(1)
            current_number = numeric_point = number
            parent = sec if NUMBERED_HEADING_OR_YEAR_RE.match(stripped) else numbered_parent
            current = (f"{parent}/n:{number}", "pont", number, [num_m.group(2) or ""])
            continue
        if current is not None:
            current[3].append(line)
        else:
            intro.append(line)
    close_child()
    provs: list[Prov] = []
    for key, kind, label, chunks in children:
        text = "\n".join(chunks).strip()
        parent = sec
        if kind == "alpont":
            parent = key.rsplit("/", 1)[0]
        elif kind == "pont" and dotted and "." in label:
            parent = key.split(".", 1)[0]
        elif kind == "pont" and ("/(" in key or (dotted and "/n:" in key)):
            parent = key.rsplit("/", 1)[0]
        vacant = operative_text(text) == ""
        provs.append(Prov(key=key, kind=kind, parent=parent, vacant=vacant, quoted=quoted, text=text, label=label))
    return provs, "\n".join(intro).strip()


def cikk_key(label: str) -> str:
    if label.startswith("paren:"):
        return "cikk:" + label[6:] + ")"
    if label.startswith("roman:"):
        return "cikk:" + label[6:]
    if label.startswith("arab:"):
        return "cikk:" + label[5:]
    return label


def build_provisions(units: list[dict], act_key: str, reorder_articles: bool) -> list[Prov]:
    if reorder_articles:
        def sort_key(unit: dict) -> tuple:
            return article_sort_key(unit["label"] if unit["kind"] != "zaro" else "zaro-file")

        # zaro points stay in their relative order after the articles
        articles = [unit for unit in units if unit["kind"] == "cikk"]
        others = [unit for unit in units if unit["kind"] != "cikk"]
        articles.sort(key=sort_key)
        units = articles + others
    state: dict[str, str] = {}
    seen_struct: set[str] = set()
    provs: list[Prov] = [
        Prov(key="act", kind="act", parent="", vacant=False, quoted=False, text="", label=act_key)
    ]
    for unit in units:
        if unit["headings"]:
            apply_headings(state, unit["headings"])
        for struct in structural_provs(state, "act"):
            if struct.key in seen_struct:
                continue
            seen_struct.add(struct.key)
            provs.append(struct)
        quoted = bool(unit.get("quoted"))
        lines = unit["lines"]
        intro_probe = "\n".join(lines[:8])
        if QUOTED_RE.search(intro_probe) or TREATY_INTRO_RE.search(intro_probe):
            quoted = True
        if unit["kind"] == "section":
            sec = unit["label"]
            children, intro = body_provs(sec, lines, quoted)
            text = intro
            if unit.get("title"):
                text = (unit["title"] + "\n" + text).strip()
            vacant = operative_text(intro) == "" and all(child.vacant for child in children)
            parent = next((item.key for item in reversed(provs) if item.kind in {"alcim", "fejezet", "cim", "resz", "konyv", "part"}), "act")
            provs.append(Prov(key=sec, kind="szakasz", parent=parent, vacant=vacant, quoted=quoted, text=text, label=sec))
            provs.extend(children)
        elif unit["kind"] == "cikk":
            sec = cikk_key(unit["label"])
            children, intro = body_provs(sec, lines, quoted)
            vacant = operative_text(intro) == "" and all(child.vacant for child in children)
            parent = next((item.key for item in reversed(provs) if item.kind in {"part", "cim", "fejezet"}), "act")
            provs.append(Prov(key=sec, kind="cikk", parent=parent, vacant=vacant, quoted=quoted, text=intro, label=sec))
            provs.extend(children)
        elif unit["kind"] == "zaro":
            sec = unit["label"]
            text = "\n".join(lines).strip()
            provs.append(
                Prov(
                    key=sec,
                    kind="zaro",
                    parent="part:ZÁRÓ ÉS VEGYES RENDELKEZÉSEK" if any(p.key.startswith("part:") for p in provs) else "act",
                    vacant=operative_text(text) == "",
                    quoted=False,
                    text=text,
                    label=sec,
                )
            )
    # unique keys, first wins
    seen: set[str] = set()
    unique: list[Prov] = []
    for prov in provs:
        if prov.key in seen:
            continue
        seen.add(prov.key)
        unique.append(prov)
    return unique


def section_list(provs: list[Prov]) -> list[str]:
    return [prov.key for prov in provs if prov.kind in {"szakasz", "cikk"}]


def neighbor_section(sections: list[str], current: str, step: int) -> str | None:
    if current not in sections:
        return None
    index = sections.index(current) + step
    if index < 0 or index >= len(sections):
        return None
    return sections[index]


SECTION_LIST_START_RE = re.compile(r"[ \t]+(?=\d)")
SECTION_LIST_NEXT_RE = re.compile(
    r"[ \t]*(?:,[ \t]*(?:(?:illetve|valamint|továbbá|és|vagy)[ \t]+)?"
    r"|[ \t]+(?:és|vagy|valamint|illetve)[ \t]+)(?:az?[ \t]+)?(?=\d)"
)


AMENDED_HOST_RE = re.compile(
    r"\b[Ee] törvénynek (?P<title>az? [^;§\n!?]{1,240}?módosításáról szóló) "
    r"\d{4}\. évi (?P<roman>[IVXLCDM]+)\. törvénnyel megállapított,? (?=\d)"
)


def amended_host_starts(text: str) -> list[int]:
    """The host is qualified explicitly. Ignore Act names inside the intervening title."""
    if "törvénnyel megállapított" not in text:
        return []
    starts: list[int] = []
    for match in AMENDED_HOST_RE.finditer(text):
        # Do not let a host expression inside an inline quotation
        # refer to the surrounding amending Act.
        if any(c in text[:match.start()] for c in '„“”«»"'):
            continue
        title = match["title"]
        plain, count = ACT_RE.subn("", title)
        # Exclude further sentence boundaries, short names and quoted passages.
        if count and roman_of(match["roman"]) and re.fullmatch(r"[\w ,\-]+", plain):
            starts.append(match.end())
    return starts


def listed_act_owners(
    text: str, owners: dict[int, str], abbrev: dict[str, str], current_act: str | None = None
) -> None:
    """Keep the named Act for each anchor in a continuous section enumeration."""
    leads: dict[int, tuple[str, bool]] = {}
    if current_act is not None:
        for i in amended_host_starts(text):
            leads[i] = (current_act, False)
    if not leads and text.count("§") < 2:
        return
    for act in ACT_RE.finditer(text):
        roman = roman_of(act["roman"])
        if not roman or not act[0].endswith("törvény"):
            continue
        lead = SECTION_LIST_START_RE.match(text, act.end())
        if not lead:
            continue
        leads[lead.end()] = (f"{act['year']}-{roman}", False)
    for match in DIRECT_SHORT_NAME_RE.finditer(text):
        owner = owners.get(match.end()) or abbrev.get(match[1])
        if owner:
            leads[match.end()] = (owner, True)
    for pos, (owner, abbreviated) in leads.items():
        first = True
        while section := SEC_RANGE_RE.match(text, pos) or SEC_AND_RE.match(text, pos) or SEC_RE.match(text, pos):
            if "\n" in section[0]:
                break
            owners[pos] = owner
            end = section.end()
            if section.re is not SEC_RE:
                # The range and joined-section patterns end at the section sign.
                suffix = re.match(r"-[a-záéíóöőúüű]+", text[end:])
                if suffix:
                    end += suffix.end()
            while True:
                _, after = paragraph_group(text, end)
                if after == end or "\n" in text[end:after]:
                    break
                end = after
            separator = SECTION_LIST_NEXT_RE.match(text, end)
            if not separator:
                break
            # A bare conjunction alone does not establish a continued short-name list.
            if abbreviated and first and not separator[0].lstrip().startswith(","):
                break
            first = False
            pos = separator.end()


def cite_text(
    text: str,
    current_act: str,
    site: str,
    section: str,
    abbrev: dict[str, str],
    quoted: bool,
    is_at: bool,
    bek: str | None = None,
    inherited: str | None = None,
    section_fallbacks: dict[str, str] | None = None,
    local_owners: dict[int, str] | None = None,
) -> list[RawRef]:
    if not text.strip():
        return []
    refs: list[RawRef] = []
    occupied: list[tuple[int, int]] = []
    # Exact start positions let only the three section recognizers below
    # assign decree ownership, without a text-window propagation rule.
    decree_prefixes = {
        match.end(): match.start()
        for match in KORM_RENDELET_PREFIX_RE.finditer(text)
    }

    decree_sections = coordinated_decree_sections(text, decree_prefixes)
    for start, _, _ in decree_sections:
        # For an implied owner, retain the snippet at this section's own offset.
        decree_prefixes.setdefault(start, start)

    def listed_section(offset: int) -> str | None:
        for left, right, sec in decree_sections:
            if left <= offset < right:
                return sec
        return None

    if section_fallbacks is None:
        section_fallbacks = SECTION_SHORT_NAMES
    direct_owners = dict(local_owners or {})
    if any(name in text for name in section_fallbacks):
        for match in DIRECT_SHORT_NAME_RE.finditer(text):
            name = match[1]
            if name in section_fallbacks and name not in abbrev:
                direct_owners[match.end()] = section_fallbacks[name]
    listed_act_owners(text, direct_owners, abbrev, None if quoted else current_act)

    def section_owner(start: int) -> str:
        if start in direct_owners:
            return direct_owners[start]
        window = text[max(0, start - 180) : start]
        return last_act_in(window, current_act, abbrev, inherited)

    def free(start: int, end: int) -> bool:
        return all(end <= left or start >= right for left, right in occupied)

    def add(
        start: int,
        end: int,
        target_act: str,
        targets: list[str],
        outside_prefix: int | None = None,
    ) -> None:
        if not free(start, end):
            return
        if outside_prefix is not None:
            # An empty Act key marks a verified external owner. Keep its local citation.
            target_act = ""
            raw = snippet(text, outside_prefix, end)
        else:
            raw = snippet(text, start, end)
        for target in targets:
            refs.append(RawRef(site=site, target_act=target_act, target=target, raw=raw, quoted=quoted))
        occupied.append((start, end))

    def section_targets(sec: str, tail_at: int) -> tuple[list[str], int]:
        """One section sign, then each bekezdés/pont group joined by 'és'."""
        targets: list[str] = []
        index = tail_at
        progressed = False
        while True:
            group, end = paragraph_group(text, index, sec)
            if end == index:
                break
            progressed = True
            targets.extend(group)
            index = end
            if not re.match(r"\s*(?:és\b|,)", text[index:]):
                break
        if not progressed:
            return [sec], tail_at
        return targets, index

    for match in SEC_RANGE_RE.finditer(text):
        expanded = expand_plain_range(match.group("a"), match.group("b"))
        target_act = section_owner(match.start())
        if expanded:
            add(
                match.start(), match.end(), target_act, expanded,
                outside_prefix=decree_prefixes.get(match.start()),
            )
        else:
            add(
                match.start(), match.end(), target_act,
                [f"range:{match.group('a')}:{match.group('b')}"],
                outside_prefix=decree_prefixes.get(match.start()),
            )

    for match in SEC_AND_RE.finditer(text):
        if not free(match.start(), match.end()):
            continue
        labels = re.findall(r"(?:\d+:)?\d+(?:/[A-Z])?", match.group("body"))
        if not labels:
            continue
        target_act = section_owner(match.start())
        tail, end = section_targets(labels[-1], match.end())
        add(
            match.start(), end, target_act, labels[:-1] + tail,
            outside_prefix=decree_prefixes.get(match.start()),
        )

    for match in SEC_RE.finditer(text):
        if not free(match.start(), match.end()):
            continue
        target_act = section_owner(match.start())
        targets, end = section_targets(match.group("s"), match.end())
        add(
            match.start(), end, target_act, targets,
            outside_prefix=decree_prefixes.get(match.start()),
        )

    for match in E_SEC_RE.finditer(text):
        if not free(match.start(), match.end()):
            continue
        targets, end = section_targets(section, match.end())
        add(match.start(), end, current_act, targets)

    for match in ELOZO_RE.finditer(text):
        if free(match.start(), match.end()):
            add(match.start(), match.end(), current_act, [f"rel:-1:{section}"])
    for match in KOV_RE.finditer(text):
        if free(match.start(), match.end()):
            add(match.start(), match.end(), current_act, [f"rel:+1:{section}"])

    for match in AT_CIKK_RE.finditer(text):
        if not free(match.start(), match.end()):
            continue
        if match.group("paren"):
            key = "cikk:" + match.group("paren").upper() + ")"
        elif match.group("roman"):
            key = "cikk:" + match.group("roman").upper()
        else:
            key = "cikk:" + match.group("arab")
        targets, end = section_targets(key, match.end())
        add(match.start(), end, "AT", targets)

    if is_at:
        inner = re.compile(
            r"(?:(?P<paren>[A-Z])\)|(?P<roman>[IVXLCDM]+)\.|(?P<arab>\d+)\.)\s*cikk\w*",
        )
        for match in inner.finditer(text):
            if not free(match.start(), match.end()):
                continue
            if match.group("paren"):
                key = "cikk:" + match.group("paren") + ")"
            elif match.group("roman"):
                key = "cikk:" + match.group("roman")
            else:
                key = "cikk:" + match.group("arab")
            targets, end = section_targets(key, match.end())
            add(match.start(), end, "AT", targets)
        for match in ZARO_RANGE_RE.finditer(text):
            if not free(match.start(), match.end()):
                continue
            start, end = int(match.group("a")), int(match.group("b"))
            if 0 <= end - start <= 40:
                add(match.start(), match.end(), "AT", [f"zaro:{n}" for n in range(start, end + 1)])
        for match in ZARO_ONE_RE.finditer(text):
            if free(match.start(), match.end()):
                add(match.start(), match.end(), "AT", ["zaro:" + match.group("n")])

    for match in FEJEZET_RE.finditer(text):
        if not free(match.start(), match.end()):
            continue
        keys = [f"fejezet:{token}" for token in expand_heading_tokens(match.group("body"))]
        if keys:
            window = text[max(0, match.start() - 80) : match.start()]
            target_act = last_act_in(window, current_act, abbrev, fallback="")
            if not target_act:
                target_act = listed_chapter_act(text, match) or inherited or current_act
            add(match.start(), match.end(), target_act, keys)

    for match in ALCIM_RE.finditer(text):
        if free(match.start(), match.end()):
            window = text[max(0, match.start() - 80) : match.start()]
            add(match.start(), match.end(), last_act_in(window, current_act, abbrev, inherited), ["alcim:" + match.group("n").upper()])

    for match in CIM_RE.finditer(text):
        if "alcím" in match.group(0).lower():
            continue
        if free(match.start(), match.end()):
            token = match.group("n")
            number = roman_of(token) or token
            window = text[max(0, match.start() - 80) : match.start()]
            add(match.start(), match.end(), last_act_in(window, current_act, abbrev, inherited), ["cim:" + number])

    for regex, kind in (
        (KONYV_WORD_RE, "konyv"),
        (KONYV_NUM_RE, "konyv"),
        (RESZ_WORD_RE, "resz"),
        (RESZ_NUM_RE, "resz"),
    ):
        for match in regex.finditer(text):
            if not free(match.start(), match.end()):
                continue
            if match.groupdict().get("word"):
                number = heading_number(match.group(0))
            else:
                token = match.group("n")
                number = roman_of(token) or token
            if not number:
                continue
            window = text[max(0, match.start() - 40) : match.start()]
            add(match.start(), match.end(), last_act_in(window, current_act, abbrev, inherited), [f"{kind}:{number}"])

    for match in MELL_RE.finditer(text):
        if free(match.start(), match.end()):
            window = text[max(0, match.start() - 40) : match.start()]
            add(match.start(), match.end(), last_act_in(window, current_act, abbrev, inherited), ["melleklet:" + match.group("n")])

    # Act and abbreviation mentions that do not carry a section.
    for match in ACT_RE.finditer(text):
        if not free(match.start(), match.end()):
            continue
        roman = roman_of(match.group("roman"))
        if not roman:
            continue
        follow = text[match.end() : match.end() + 90]
        if "§" in follow or re.search(r"cikk", follow, re.IGNORECASE):
            continue
        add(match.start(), match.end(), f"{match.group('year')}-{roman}", ["act"])

    if abbrev:
        names, pattern = abbrev_matcher(tuple(abbrev))
        for match in pattern.finditer(text):
            if not free(match.start(), match.end()):
                continue
            follow = text[match.end() : match.end() + 40]
            if "§" in follow or re.search(r"cikk", follow, re.IGNORECASE):
                continue
            for name in names:
                if text[match.start() : match.start() + len(name)] == name:
                    add(match.start(), match.end(), abbrev[name], ["act"])
                    break

    # A paragraph or point named on its own belongs to this section.
    for match in BEK_RE.finditer(text):
        if not free(match.start(), match.start() + 1):
            continue
        listed = listed_section(match.start())
        targets, end = section_targets(listed or section, match.start())
        if end == match.start():
            continue
        add(match.start(), end, "" if listed else current_act, targets)
    for match in PONT_RE.finditer(text):
        if not free(match.start(), match.end()):
            continue
        # An unqualified match can start inside a longer label such as "ba)".
        # Its suffix alone cannot name point a) of the current paragraph.
        start = match.start("body")
        if start and text[start - 1].isalpha():
            continue
        letters = expand_letters(match.group("body"), 1)
        listed = listed_section(match.start())
        prefix = listed or (f"{section}/({bek})" if bek else section)
        add(match.start(), match.end(), "" if listed else current_act, [f"{prefix}/{letter}" for letter in letters])
    return refs


def _bek_of(key: str) -> str | None:
    match = re.search(r"/\((\d+[a-z]?)\)", key, flags=re.IGNORECASE)
    if match:
        return match.group(1)
    return None


def site_section(prov: Prov) -> str:
    if prov.kind in {"szakasz", "cikk"}:
        return prov.key
    if prov.kind in {"bekezdes", "pont", "alpont"}:
        key = prov.key
        if "/(" in key:
            return key.split("/(", 1)[0]
        if "/n:" in key:
            return key.split("/n:", 1)[0]
        # A point can attach directly to a suffixed section, e.g.
        # 76/A/d. Only the slash after the suffix starts a child path.
        if section := re.match(r"(?:\d+:)?\d+/[A-Z](?=/)", key):
            return section[0]
        return key.split("/", 1)[0]
    return prov.key


def inherited_act(
    key: str,
    text_of: dict[str, str],
    parent_of: dict[str, str],
    abbrev: dict[str, str],
    host: str,
) -> str | None:
    """An Act named in a parent chapeau, above the point that cites its sections."""
    seen: set[str] = set()
    current = parent_of.get(key, "")
    while current and current not in seen:
        seen.add(current)
        named = last_act_in(text_of.get(current, "")[-500:], host, abbrev, fallback="\0")
        if named != "\0" and named != host:
            return named
        if named == host and "e törvény" in text_of.get(current, "").lower():
            return None
        current = parent_of.get(current, "")
    return None


SELECTION_RE = re.compile(
    rf"^(?:[Aa]z?\s+)?({SHORT_TOKEN})\.\s+rendelkezései\s+közül\s+(?:az?\s+)?(?=\d)"
)


def selection_starts(text: str, offset: int) -> set[int]:
    """Keep the scope within one point. Require a numbered anchor for every §."""
    end = text.rfind("§") + 1
    body = text[offset:end]
    if body.count("§") < 2:
        return set()
    # Do not carry the named Act across sentence endings, other instruments,
    # another abbreviation, or a reference to the current provision.
    remainder = re.sub(r"\b\d+(?:[a-z]|/[A-Z])?\.", "", body)
    if re.search(r'[.;?!\n:"„”]|\b(?:törvény|Alaptörvény|rendelet|határozat|cikk)\w*', remainder, re.I):
        return set()
    heads = {m.start() for m in SEC_RE.finditer(text, offset, end)}
    if len(heads) != body.count("§"):
        return set()
    for pattern in (SEC_RANGE_RE, SEC_AND_RE):
        heads.update(m.start() for m in pattern.finditer(text, offset, end))
    return heads if offset in heads else set()


def local_section_owners(provs: list[Prov], abbrev: dict[str, str]) -> dict[str, dict[int, str]]:
    """Resolve direct uses after an unambiguous numbered declaration in this Act."""
    targets: dict[str, set[str]] = {}
    first: dict[str, tuple[int, int]] = {}
    modifiers: dict[str, set[str]] = {}
    for i, prov in enumerate(provs):
        if prov.quoted or not ABBR_TRIGGER_RE.search(prov.text):
            continue
        for definition in LOCAL_DECLARATION_RE.finditer(prov.text):
            name = definition["name"]
            if name in abbrev or name in SECTION_SHORT_NAMES:
                continue
            if definition["modifier"]:
                # The last word of a longer defined name is not a direct use.
                modifiers.setdefault(name, set()).add(definition["modifier"].lower())
                continue
            before = prov.text[:definition.start()].rstrip()
            acts = list(ACT_RE.finditer(before))
            target = ""
            if (not definition["joint"] and definition["sep"] == ":"
                    and acts and acts[-1].end() == len(before)):
                last = acts[-1]
                roman = roman_of(last["roman"])
                if roman:
                    target = f"{last['year']}-{roman}"
            # A collective, title-only or conflicting declaration blocks inference.
            targets.setdefault(name, set()).add(target)
            first.setdefault(name, (i, definition.end()))
    valid = {name: next(iter(keys)) for name, keys in targets.items() if len(keys) == 1 and "" not in keys}
    owners: dict[str, dict[int, str]] = {}
    if valid:
        for i, prov in enumerate(provs):
            if prov.quoted or "§" not in prov.text:
                continue
            lead = SELECTION_RE.match(prov.text) if prov.kind == "pont" else None
            if lead and lead[1] in valid and (i, lead.start()) >= first[lead[1]]:
                for start in selection_starts(prov.text, lead.end()):
                    owners.setdefault(prov.key, {})[start] = valid[lead[1]]
            for match in DIRECT_SHORT_NAME_RE.finditer(prov.text):
                name = match[1]
                if name in valid and (i, match.start()) >= first[name]:
                    previous = re.search(r"([\w.-]+)\s+$", prov.text[:match.start()])
                    if previous:
                        word = previous[1].lower()
                        if word in {"régi", "új", "korábbi", "előző"} or word in modifiers.get(name, ()):
                            continue
                    owners.setdefault(prov.key, {})[match.end()] = valid[name]
    return owners


def cite_act(act: Act, abbrev: dict[str, str]) -> None:
    sections = section_list(act.provs)
    # A numbered definition in this Act can qualify or contradict an official
    # short name. In that case leave ownership to ordinary citation resolution.
    fallbacks = {name: key for name, key in SECTION_SHORT_NAMES.items() if name not in abbrev}
    for prov in act.provs:
        if not fallbacks:
            break
        if "továbbiakban" in prov.text.lower() and any(name in prov.text for name in fallbacks):
            for name, target in abbrev_declarations(prov.text, ""):
                if target and name in fallbacks and target != fallbacks[name]:
                    del fallbacks[name]
    local_owners = local_section_owners(act.provs, abbrev)
    is_at = act.key == "AT"
    text_of = {prov.key: prov.text for prov in act.provs}
    parent_of = {prov.key: prov.parent for prov in act.provs}
    refs: list[RawRef] = []
    for prov in act.provs:
        if prov.kind in {"act", "konyv", "resz", "part", "cim", "fejezet", "alcim"}:
            continue
        if not prov.text.strip():
            continue
        found = cite_text(
            prov.text,
            act.key,
            prov.key,
            site_section(prov),
            abbrev,
            prov.quoted,
            is_at and prov.kind in {"cikk", "bekezdes", "pont", "alpont", "zaro"},
            bek=prov.label if prov.kind == "bekezdes" else _bek_of(prov.key),
            inherited=inherited_act(prov.key, text_of, parent_of, abbrev, act.key),
            section_fallbacks=fallbacks,
            local_owners=local_owners.get(prov.key),
        )
        for ref in found:
            if ref.target.startswith("rel:"):
                step = -1 if ref.target.startswith("rel:-1:") else 1
                current = ref.target.split(":", 2)[2]
                neighbor = neighbor_section(sections, current, step)
                if neighbor is None:
                    continue
                ref = RawRef(ref.site, ref.target_act, neighbor, ref.raw, ref.quoted)
            refs.append(ref)
    act.refs = refs


def abbrev_declarations(text: str, current_act: str):
    # This word is mandatory in ABBR_DEF_RE and unchanged by normalize().
    if not ABBR_TRIGGER_RE.search(text):
        return
    text = normalize(text)
    previous_end = 0
    for match in ABBR_DEF_RE.finditer(text):
        # The old lazy prefix began up to 240 characters before this ending,
        # never inside the previous non-overlapping declaration.
        start = max(previous_end, match.start() - 240)
        window = text[start : match.end("ending")]
        previous_end = match.end()
        act_matches = list(ACT_RE.finditer(window))
        target = current_act
        if act_matches:
            last = act_matches[-1]
            roman = roman_of(last.group("roman"))
            if roman:
                target = f"{last.group('year')}-{roman}"
        raw_name = match.group("name")
        # "Kkvt." or "Ptk." ; skip long ordinary phrases
        for piece in re.split(r",| és ", raw_name):
            piece = piece.strip().strip(".")
            if not piece or len(piece) > 24 or " " in piece:
                continue
            if not re.match(r"[A-ZÁÉÍÓÖŐÚÜŰ]", piece):
                continue
            if piece.lower() in {"törvény", "rendelet"}:
                continue
            yield piece, target


def extract_abbrevs(text: str, current_act: str) -> dict[str, str]:
    return dict(abbrev_declarations(text, current_act))


def parse_readme(text: str) -> dict[str, str]:
    text = normalize(text)
    title = ""
    for line in text.splitlines():
        if line.startswith("# "):
            title = line[2:].strip()
            break
    url_match = re.search(r"https://njt\.jog\.gov\.hu/\S+", text)
    rows = []
    for line in text.splitlines():
        match = re.match(r"\|\s*(\d{4}-\d{2}-\d{2})\s*\|\s*([^|]+?)\s*\|\s*([^|]+?)\s*\|", line)
        if match and "Hatályos" not in match.group(1):
            rows.append((match.group(1), match.group(2).strip(), match.group(3).strip()))
    edition_date, amended_by, edition_njt = "", "", ""
    if rows:
        edition_date, amended_by, edition_njt = rows[-1]
        edition_njt = edition_njt.split()[0]
    return {
        "title": title,
        "njt_url": url_match.group(0) if url_match else "",
        "edition_date": edition_date,
        "amended_by": amended_by,
        "edition_njt": edition_njt,
    }


def annex_key(filename: str) -> str | None:
    match = re.match(r"melleklet-(.+)\.md$", filename)
    if not match:
        return None
    stem = match.group(1)
    if stem.isdigit():
        return "melleklet:" + stem
    if re.fullmatch(r"[ivxlcdm]+", stem):
        roman = roman_of(stem)
        return "melleklet:" + roman if roman else None
    return "melleklet:" + stem


def act_key_from_dir(path: Path) -> tuple[str, int, str] | None:
    match = re.match(r"(\d{4})-evi-([ivxlcdm]+)-torveny", path.name)
    if not match:
        return None
    roman = roman_of(match.group(2))
    if roman is None:
        return None
    year = int(match.group(1))
    return (f"{year}-{roman}", year, roman)


def load_act(directory: Path, abbrev_out: dict[str, list[str]]) -> Act | None:
    if directory.name == "alaptorveny":
        ident = ("AT", 2011, "AT")
        zaro = False
        reorder = True
    else:
        parsed = act_key_from_dir(directory)
        if parsed is None:
            return None
        ident = parsed
        zaro = False
        reorder = False
    key, year, roman = ident
    readme_path = directory / "README.md"
    meta = parse_readme(readme_path.read_text(encoding="utf-8")) if readme_path.exists() else {
        "title": key,
        "njt_url": "",
        "edition_date": "",
        "amended_by": "",
        "edition_njt": "",
    }
    files = [
        path for path in directory.glob("*.md")
        if path.name not in {"README.md", "preambulum.md", "nemzeti-hitvallas.md"}
        and not path.name.startswith("melleklet")
    ]
    files.sort(key=file_sort_key)
    units: list[dict] = []
    abbrev: dict[str, str] = {}
    hitvallas = directory / "nemzeti-hitvallas.md"
    if hitvallas.exists():
        units.append(
            {
                "headings": [],
                "kind": "cikk",
                "label": "hitvallas",
                "title": "",
                "lines": normalize(hitvallas.read_text(encoding="utf-8")).splitlines(),
            }
        )
    preamble = directory / "preambulum.md"
    if preamble.exists():
        units.append(
            {
                "headings": [],
                "kind": "section",
                "label": "preambulum",
                "title": "",
                "lines": normalize(preamble.read_text(encoding="utf-8")).splitlines(),
            }
        )
    for path in files:
        text = path.read_text(encoding="utf-8")
        for name, target in extract_abbrevs(text, key).items():
            abbrev.setdefault(name, target)
        is_zaro = path.name == "zaro-rendelkezesek.md"
        units.extend(read_units(text, zaro=is_zaro or zaro))
    for name, target in abbrev.items():
        abbrev_out.setdefault(name, [])
        if target not in abbrev_out[name]:
            abbrev_out[name].append(target)
    provs = build_provisions(units, key, reorder_articles=reorder)
    have = {prov.key for prov in provs}
    for path in sorted(directory.glob("melleklet*.md")):
        label = annex_key(path.name)
        if label and label not in have:
            provs.append(
                Prov(key=label, kind="melleklet", parent="act", vacant=False, quoted=True, text="", label=label)
            )
            have.add(label)
    # Nemzeti hitvallás has no cikk line; give it a real node if we inserted a stub.
    if any(unit["label"] == "hitvallas" for unit in units):
        if not any(prov.key == "hitvallas" for prov in provs):
            text = (directory / "nemzeti-hitvallas.md").read_text(encoding="utf-8")
            provs.append(
                Prov(key="hitvallas", kind="hitvallas", parent="act", vacant=False, quoted=False, text=normalize(text), label="hitvallas")
            )
    return Act(
        key=key,
        title=meta["title"],
        year=year,
        roman=roman,
        edition_date=meta["edition_date"],
        edition_njt=meta["edition_njt"],
        amended_by=meta["amended_by"],
        njt_url=meta["njt_url"],
        path=str(directory),
        provs=provs,
    )


def merge_abbrev(collected: dict[str, list[str]], acts: set[str]) -> dict[str, str]:
    merged: dict[str, str] = {}
    for name, targets in collected.items():
        unique = []
        for target in targets:
            if target not in unique:
                unique.append(target)
        if len(unique) == 1:
            merged[name] = unique[0]
    for name, target in SEED_ABBREV.items():
        if target not in acts:
            continue
        if name not in merged:
            merged[name] = target
    return merged


def short_index(provs: list[Prov]) -> dict[str, list[str]]:
    """Map a short structural label to every full key that bears it."""
    index: dict[str, list[str]] = {}
    for prov in provs:
        index.setdefault(prov.key, []).append(prov.key)
        if prov.kind in {"fejezet", "alcim", "cim", "konyv", "resz", "part"}:
            index.setdefault(prov.key, [])
        # alponts can be cited by their trailing letters under the section
        if prov.kind == "alpont":
            section = site_section(prov)
            short = f"{section}/alpont:{prov.label}"
            index.setdefault(short, []).append(prov.key)
    return index


def provision_map(act: Act) -> dict[str, Prov]:
    cached = getattr(act, "_pmap", None)
    if cached is None:
        cached = {prov.key: prov for prov in act.provs}
        setattr(act, "_pmap", cached)
    return cached


def structural_head(segment: str) -> str:
    """`fejezet:XI A fiatalkorúakra ...` -> `fejezet:XI`. Part names stay whole."""
    if segment.startswith("part:"):
        return segment
    return segment.split(" ", 1)[0]


def structural_heads(key: str) -> list[str]:
    return [structural_head(segment) for segment in key.split("/") if segment]


def structural_aliases(target: str) -> set[str]:
    """Citation labels that name the same Könyv / Rész / Cím / Fejezet."""
    head = structural_head(target)
    found = {head}
    kind, _, token = head.partition(":")
    if kind == "resz" and token:
        if token.isdigit():
            found.add("resz:" + to_roman(int(token)))
        else:
            value = parse_roman(token)
            if value:
                found.add(f"resz:{value}")
    return found


def structural_hits(provs: list[Prov], target: str) -> list[str]:
    """The cited unit is the last segment of a heading key, not a parent in the path."""
    aliases = structural_aliases(target)
    hits: list[str] = []
    for prov in provs:
        if prov.kind not in {"fejezet", "alcim", "cim", "konyv", "resz", "part", "melleklet"}:
            continue
        # A slash can be part of the number (24/B) or of the title.
        # Remove only the recorded parent path, if present.
        last = prov.key.removeprefix(prov.parent + "/")
        if structural_head(last) in aliases:
            hits.append(prov.key)
    return hits


def alias_target(keys: dict[str, Prov], target: str) -> str:
    """Old Acts call a cikk '§', and a Rész may be stored as a roman or as a number."""
    if target in keys:
        return target
    cikk = "cikk:" + target
    if cikk in keys:
        return cikk
    if target.startswith("cikk:") and target[5:] in keys:
        return target[5:]
    if target.startswith("resz:"):
        token = target.split(":", 1)[1]
        if token.isdigit():
            roman = to_roman(int(token))
            if f"resz:{roman}" in keys:
                return f"resz:{roman}"
        else:
            value = parse_roman(token)
            if value and f"resz:{value}" in keys:
                return f"resz:{value}"
    return target


def short_point(keys: dict[str, Prov], section: str, label: str, raw: str) -> str | None:
    """Recover an omitted paragraph only for an explicitly cited, complete point list."""
    sec = SEC_RE.match(raw)
    if not sec or sec["s"] != section:
        return None
    points = PONT_RE.fullmatch(raw, sec.end())
    if not points:
        return None
    labels = expand_letters(points["body"], 1)
    if label not in labels:
        return None
    parents = set()
    for p in keys.values():
        if p.kind != "pont" or not re.fullmatch(r"[a-z]", p.label):
            continue
        if p.parent == section:
            return None
        parent = keys.get(p.parent)
        if parent and parent.kind == "bekezdes" and parent.parent == section:
            parents.add(p.parent)
            if len(parents) > 1:
                return None
    if len(parents) != 1:
        return None
    parent = next(iter(parents))
    if all(f"{parent}/{part}" in keys for part in labels):
        return f"{parent}/{label}"
    return None


def classify_ref(ref: RawRef, acts: dict[str, Act], shorts: dict[str, dict[str, list[str]]]) -> tuple[str, str]:
    if ref.quoted:
        return ("quoted", ref.target)
    if ref.target_act == "":  # The section group has an identified external owner.
        return ("outside", ref.target)
    act = acts.get(ref.target_act)
    if act is None:
        if DEKRET_RE.search(ref.raw):
            return ("outside", ref.target)
        return ("miss_act", ref.target)
    target = ref.target
    if target.startswith(site_section_of_target(target) + "/alpont:") or "/alpont:" in target:
        options = shorts.get(ref.target_act, {}).get(target, [])
        if len(options) == 1:
            target = options[0]
        elif len(options) == 0:
            return ("miss_prov", target)
        else:
            return ("ambiguous", target)
    keys = provision_map(act)
    target = alias_target(keys, target)
    if target in keys:
        # A heading without a title can have the same number as a titled
        # one. An exact label alone does not distinguish the two.
        if (keys[target].kind in {"konyv", "resz", "cim", "fejezet", "alcim"}
                and " " not in target and len(structural_hits(act.provs, ref.target)) > 1):
            return ("ambiguous", ref.target)
        vacant = keys[target].vacant
        return ("hit_vacant" if vacant else "hit", target)
    container, _, label = target.rpartition("/")
    if (re.fullmatch(r"[a-z]", label) and container in keys
            and keys[container].kind == "szakasz"):
        selected = short_point(keys, container, label, ref.raw)
        if selected:
            return ("hit_vacant" if keys[selected].vacant else "hit", selected)
    if (re.fullmatch(r"[a-z]{2}", label) and label not in DIGRAPHS
            and container in keys and keys[container].kind in {"szakasz", "bekezdes"}):
        # A citation can omit the parent letter, as in "3. § aa) alpontja".
        # Never search another paragraph, or infer the parent from the label alone.
        nested = [
            p for p in act.provs
            if p.kind == "alpont" and p.label == label and p.parent in keys
            and keys[p.parent].kind == "pont" and keys[p.parent].parent == container
        ]
        if len(nested) > 1:
            return ("ambiguous", target)
        if nested and nested[0].parent == f"{container}/{label[0]}":
            prov = nested[0]
            return ("hit_vacant" if prov.vacant else "hit", prov.key)
    section, _, number = target.partition("/n:")
    if number.isdigit() and section in keys and keys[section].kind == "szakasz":
        # A short citation can omit the paragraph that contains the numbered point.
        options = [
            prov.key for prov in act.provs
            if prov.kind == "pont" and prov.label == number
            and keys[prov.parent].kind == "bekezdes" and keys[prov.parent].parent == section
        ]
    elif structural_head(target).split(":", 1)[0] in {"fejezet", "alcim", "cim", "konyv", "resz", "part", "melleklet"}:
        # A heading key is `fejezet:XI` plus an optional short title.
        # A citation names the number only. Several books may reuse Fejezet I.
        options = structural_hits(act.provs, target)
    else:
        return ("miss_prov", target)
    if len(options) == 1:
        chosen = options[0]
        return ("hit_vacant" if keys[chosen].vacant else "hit", chosen)
    if len(options) > 1:
        return ("ambiguous", target)
    return ("miss_prov", target)


def site_section_of_target(target: str) -> str:
    if "/(" in target:
        return target.split("/(", 1)[0]
    if "/n:" in target:
        return target.split("/n:", 1)[0]
    if "/alpont:" in target:
        return target.split("/alpont:", 1)[0]
    return target.split("/", 1)[0]


def comparable_section(key: str) -> tuple[int, int, str] | None:
    if key.startswith("cikk:") and key[5:].isdigit():
        return (0, int(key[5:]), "")
    return parse_sec_label(key)


def sections_between(keys: list[str], left: str, right: str) -> list[str]:
    lo = comparable_section(left)
    hi = comparable_section(right)
    if lo is None or hi is None or hi < lo:
        return []
    found = []
    for key in keys:
        parsed = comparable_section(key)
        if parsed is not None and lo <= parsed <= hi:
            found.append(key)
    found.sort(key=lambda key: comparable_section(key) or (0, 0, ""))
    return found


def explode_ranges(acts: list[Act]) -> None:
    by_key = {act.key: act for act in acts}
    for act in acts:
        expanded: list[RawRef] = []
        for ref in act.refs:
            if not ref.target.startswith("range:"):
                expanded.append(ref)
                continue
            _, left, right = ref.target.split(":", 2)
            target = by_key.get(ref.target_act)
            keys = [prov.key for prov in target.provs if prov.kind in {"szakasz", "cikk"}] if target else []
            found = sections_between(keys, left, right)
            if not found:
                expanded.append(RawRef(ref.site, ref.target_act, left, ref.raw, ref.quoted))
                if right != left:
                    expanded.append(RawRef(ref.site, ref.target_act, right, ref.raw, ref.quoted))
                continue
            for key in found:
                expanded.append(RawRef(ref.site, ref.target_act, key, ref.raw, ref.quoted))
            if left not in found:
                expanded.append(RawRef(ref.site, ref.target_act, left, ref.raw, ref.quoted))
            if right not in found:
                expanded.append(RawRef(ref.site, ref.target_act, right, ref.raw, ref.quoted))
        act.refs = expanded


def load_corpus(root: Path, only: set[str] | None = None) -> tuple[list[Act], dict[str, str]]:
    collected: dict[str, list[str]] = {}
    acts: list[Act] = []
    alap = root / "alaptorveny"
    if alap.is_dir() and (only is None or "AT" in only):
        act = load_act(alap, collected)
        if act:
            acts.append(act)
    torvenyek = root / "torvenyek"
    if torvenyek.is_dir():
        for year_dir in sorted(torvenyek.iterdir()):
            if not year_dir.is_dir():
                continue
            for act_dir in sorted(year_dir.iterdir()):
                if not act_dir.is_dir():
                    continue
                ident = act_key_from_dir(act_dir)
                if ident is None:
                    continue
                if only is not None and ident[0] not in only:
                    continue
                act = load_act(act_dir, collected)
                if act:
                    acts.append(act)
    present = {act.key for act in acts}
    abbrev = merge_abbrev(collected, present)
    for act in acts:
        cite_act(act, abbrev)
    explode_ranges(acts)
    return acts, abbrev
