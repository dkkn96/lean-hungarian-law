#!/usr/bin/env python3
"""Build the Lean structure library from the local hungary-law snapshot.

Usage:
  python3 tools/generate.py golden
  python3 tools/generate.py emit [--only 2013-V,AT]
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from tools.check_keys import check_tree  # noqa: E402
from tools.hu_law import (  # noqa: E402
    abbrev_declarations,
    last_act_in,
    Act,
    apply_headings,
    build_provisions,
    cap_text,
    cite_act,
    cite_text,
    classify_heading,
    classify_ref,
    explode_ranges,
    load_corpus,
    normalize,
    parse_roman,
    read_units,
    structural_hits,
    site_section,
    Prov,
    ACT_TITLE_CAP,
)

SNAPSHOT_SHA = "b98b5f0ff1ffe560ff4118562596db1bd5062677"
SNAPSHOT_COMMITTER = "2026-10-10T12:00:00+02:00"
SOURCE_REPO = "https://github.com/lexifina/hungary-law"
SNAPSHOT_DIR = ROOT / "src-data" / "hungary-law"


def lean_string(value: str) -> str:
    escaped = value.replace("\\", "\\\\").replace('"', '\\"').replace("\n", " ")
    return '"' + escaped + '"'


def lean_name(act_key: str) -> str:
    return "a_" + act_key.replace("-", "_")


def act_sort_key(act: Act) -> tuple:
    roman = parse_roman(act.roman) or 0
    return (act.year, roman, act.key)


def golden() -> None:
    abbrev = {"Ptk": "2013-V", "Pp": "2016-CXXX", "Btk": "2012-C", "Módtv6": "2025-XCII"}
    cases = [
        (
            "2010-CXXX",
            "1",
            None,
            "a 2. § (5) bekezdés c) és d) pontja",
            ["2/(5)/c", "2/(5)/d"],
        ),
        (
            "2010-CXXX",
            "1",
            None,
            "a 3-6. § és a 28/B. § (4) bekezdése",
            ["3", "4", "5", "6", "28/B/(4)"],
        ),
        (
            "2016-CXXX",
            "442",
            None,
            "a Ptk. 2:25. §-ában és 2:26. §-ában",
            ["2013-V 2:25", "2013-V 2:26"],
        ),
        (
            "2016-CXXX",
            "591",
            None,
            "A Pp. 121. § (1) bekezdés c)-f) pontjában",
            ["121/(1)/c", "121/(1)/d", "121/(1)/e", "121/(1)/f"],
        ),
        (
            "2010-CXXX",
            "1",
            None,
            "az Alaptörvény I) cikk (2) bekezdése és az Alaptörvény I. cikk (1) bekezdése",
            ["AT cikk:I)/(2)", "AT cikk:I/(1)"],
        ),
        (
            "2012-C",
            "26",
            None,
            "197. § (2) bekezdés, (3) bekezdés a) pont, (4)-(4a) bekezdés",
            ["197/(2)", "197/(3)/a", "197/(4)", "197/(4a)"],
        ),
        # Synthetic citations exercise disjoint numbered bekezdés ranges.
        (
            "2099-I",
            "1",
            None,
            "a 42. § (1)-(3), (6)-(8) és (10) bekezdésében",
            ["42/(1)", "42/(2)", "42/(3)", "42/(6)", "42/(7)", "42/(8)", "42/(10)"],
        ),
        (
            "2099-I",
            "1",
            None,
            "a 43. § (1), (3) bekezdésében",
            ["43/(1)", "43/(3)"],
        ),
        (
            "2099-I",
            "1",
            None,
            "a 44. § (1)-(3), (4a)-(6a), (10)-(35), (9)-(7) bekezdésében",
            ["44/(1)", "44/(2)", "44/(3)", "44/(4a)", "44/(6a)", "44/(10)", "44/(35)", "44/(9)", "44/(7)"],
        ),
        (
            "1996-LVII",
            "1",
            None,
            "a VI. Fejezetben",
            ["fejezet:VI"],
        ),
        (
            "2099-I",
            "6",
            None,
            "az 5. § (2) bekezdés 3. pontjának példája",
            ["5/(2)/n:3"],
        ),
        (
            "2099-I",
            "6",
            None,
            "az 5. § (2) bekezdés 1., 3. és 6. pontjának példája",
            ["5/(2)/n:1", "5/(2)/n:3", "5/(2)/n:6"],
        ),
        (
            "2099-I",
            "6",
            None,
            "az 5. § (2) bekezdés 1, 3 vagy az 5. pontjának példája",
            ["5/(2)/n:1", "5/(2)/n:3", "5/(2)/n:5"],
        ),
        (
            "2099-I",
            "6",
            None,
            "Az 5. § (2) bekezdése 1,5 pontot ír elő.",
            ["5/(2)"],
        ),
        (
            "2099-I",
            "6",
            None,
            "Az 5. § (2) bekezdése 1 és 3 pont közötti értéket ír elő.",
            ["5/(2)"],
        ),
        (
            "2099-I",
            "6",
            None,
            "Az 5. § (2) bekezdése 1 vagy 2 pontot ír elő.",
            ["5/(2)"],
        ),
        (
            "2099-I",
            "6",
            None,
            "az 5. § 1-3. pontjának példája",
            ["5/n:1", "5/n:2", "5/n:3"],
        ),
    ]
    # Synthetic tails on one paragraph. A rejected tail leaves the paragraph citation intact.
    cases.extend([
        ("2099-I", "3", None, "12. § 4.7. pontja", ["12/n:4.7"]),
        ("2099-I", "3", None, "12. § 4.7. pont d) alpontja", ["12/n:4.7/d"]),
        ("2099-I", "3", None, "12. § 2099.01.01.", ["12"]),
        ("2099-I", "3", None, "12. § 4.7.9. pont", ["12"]),
    ])
    point_list_cases = [
        ("2–4., 7. és a 9–10. pontja", [2, 3, 4, 7, 9, 10]),
        ("1 vagy az 5–7. pontja", [1, 5, 6, 7]),
        ("2–33., 8–5. pontja", [2, 33, 8, 5]),
        ("1, 3–5 pontot", []),
        ("1,5–2,5 pontot", []),
        ("1., 3– és 8. pontja", []),
        ("1., 2024-06-03. pontja", []),
        ("1., +3–5. pontja", []),
        ("1., -3–5. pontja", []),
    ]
    for tail, points in point_list_cases:
        expected = [f"5/(2)/n:{number}" for number in points] or ["5/(2)"]
        cases.append(("2099-I", "6", None, f"5. § (2) bekezdés {tail}", expected))
    # Invented examples. Each point has a parent that names a different Act.
    host, parent, named = "2099-I", "2098-II", "2097-III"
    act_name = "a 2097. évi III. törvény"
    parallel = act_name + " IV. Fejezetében foglalt régi minta, "
    actions = act_name + " szerinti ellenőrzött mintával végzett mérés, műhelyben végzett adatgyűjtés, "
    remote = act_name + " alapján végzett előzetes vizsgálat eredményét figyelembe véve "
    chapter_cases = [
        (parallel + "V. Fejezetében foglalt új minta", [named, named]),
        (actions + "VI–VIII. Fejezetében foglalt minta", [named] * 3),
        (remote + "a bevezető részben megjelölt törvény VI. Fejezetében foglalt minta", [parent]),
        (actions + "a bevezető részben megjelölt törvény VI. Fejezetében foglalt minta", [parent]),
        (actions + "VI. Fejezetben foglalt minta", [parent]),
        (parallel + "V. Fejezetében foglalt új adat", [named, parent]),
        (parallel + "e törvény V. Fejezetében foglalt új minta", [named, host]),
        (parallel + "a Ptk. V. Fejezetében foglalt új minta", [named, abbrev["Ptk"]]),
        (actions + "a 8. § alapján a VI. Fejezetében foglalt minta", [parent]),
        (actions.rstrip(", ") + ". A VI. Fejezetében foglalt minta", [parent]),
        (actions.rstrip(", ") + "; a VI. Fejezetében foglalt minta", [parent]),
    ]
    # Separate ranges can share a single trailing point or subpoint marker.
    letter_lists = [
        ("b)–e) vagy h)–i) pontja", ["b", "c", "d", "e", "h", "i"]),
        ("a), c)–e) pontjai", ["a", "c", "d", "e"]),
        ("a)–c) és g) pontját", ["a", "b", "c", "g"]),
        ("k) és b)–d) pontja", ["k", "b", "c", "d"]),
        ("a)–c), b)–d) és a) pontja", ["a", "b", "c", "d"]),
        ("b)–d), g) és j)–l) pontja", ["b", "c", "d", "g", "j", "k", "l"]),
        ("A) – C) VAGY F) pontja", ["a", "b", "c", "f"]),
        ("ba)–bc) és bf) alpontja", ["ba", "bb", "bc", "bf"]),
        ("ba)–bc), ca)–cc) alpontja", ["ba", "bb", "bc", "ca", "cb", "cc"]),
        ("bb)–cd) és cg) alpontja", ["bb", "cd", "cg"]),
        ("f)–b) és k) pontja", ["f", "b", "k"]),
        ("a)–z) és c) pontja", ["a", "z", "c"]),
    ]
    for tail, labels in letter_lists:
        expected = [f"12/(2)/{label}" for label in labels]
        cases.append(("2099-I", "3", None, "12. § (2) bekezdés " + tail, expected))
    # The named Act can be more than one lookback window away in a long list.
    long_prefix = "2099. évi II. törvény " + ", ".join(
        f"{n}. § (1) bekezdésében" for n in range(1, 13)
    )
    long_lists = [
        (", 13. § (1) bekezdésében", "2099-II"),
        (", a 13. §-ában", "2099-II"),
        (" és a 13. §-ában", "2099-II"),
        (", valamint a 13. §-ában", "2099-II"),
        (". A 13. §-ában", "2099-I"),
        (",\n13. §-ában", "2099-I"),
        (" leírt példa után a 13. §-ában", "2099-I"),
        (", e törvény 13. §-ában", "2099-I"),
        (", 2099. évi III. törvény 13. §-ában", "2099-III"),
    ]
    for tail, owner in long_lists:
        rows = cite_text(long_prefix + tail, "2099-I", "20", "20", {}, False, False)
        if [(r.target_act, r.target.split("/")[0]) for r in rows] != [
            *(("2099-II", str(n)) for n in range(1, 13)), (owner, "13")
        ]:
            raise SystemExit(f"FAIL section owners in list ending {tail!r}")
    # Mixed-width labels must stay under the section that introduces the list.
    for tail, labels in [
        ("b), dc), df)–dh), j)–l) pontja", ["b", "dc", "df", "dg", "dh", "j", "k", "l"]),
        ("ca), cb), d) és f) pontjai", ["ca", "cb", "d", "f"]),
        ("ba)–bc) és e) pontját", ["ba", "bb", "bc", "e"]),
        ("a), ca)–cb), ca) és a) pontja", ["a", "ca", "cb"]),
        ("c), da), db) pontja", ["c", "da", "db"]),
    ]:
        cases.append(("2099-I", "3", "7", "12. § (2) bekezdés " + tail,
                      [f"12/(2)/{label}" for label in labels]))
    # Free-standing point matches must begin at a full label.
    cases.extend([
        ("2099-I", "3", "2", "ba) pontja", []),
        ("2099-I", "3", "2", "sz) pont", []),
        ("2099-I", "3", "2", "üa) pont", []),
        ("2099-I", "3", "2", "a) pontja és ba) pontja", ["3/(2)/a"]),
        ("2099-I", "3", "2", "az a)–b) és d) pont", ["3/(2)/a", "3/(2)/b", "3/(2)/d"]),
        ("2099-I", "3", "2", "12. § aa) pont", ["12/aa"]),
        ("2099-I", "3", "2", "12. § b), dc), df)–dm), f)–i) pontja",
         ["12/b", "12/dc", "12/df", "12/dg", "12/dh", "12/di", "12/dj", "12/dk", "12/dl", "12/dm",
          "12/f", "12/g", "12/h", "12/i"]),
        ("2099-I", "3", "2", "12. § ba) és c) pontja", ["12"]),
        ("2099-I", "3", "2", "12. § ba), ba) és c) pontja", ["12"]),
        ("2099-I", "3", "2", "12. § a), ba), ca) pontja", ["12"]),
        ("2099-I", "3", "2", "12. § a), cr)–ct) pontja", ["12"]),
        ("2099-I", "3", "2", "12. § d) és zs) pontja", ["12"]),
        ("2099-I", "3", "2", "12. § a)–bc) pontja", ["12"]),
    ])
    heading_cases = [
        (
            "Addig is tehát, mig a háború törvényeiről kimeritőbb törvénykönyv lesz alkotható, a magas szerződő Felek helyénvalónak tartják megállapítani ezt.",
            "aside",
        ),
        (
            "(b) Tárgykijelölés. A Felek biztosítják, hogy e rész alkalmazandó, és hogy a kötelezettség teljesül.",
            "aside",
        ),
        ("Az üzletrész", "name"),
        ("ELSŐ KÖNYV", "konyv"),
        ("XI. Fejezet", "fejezet"),
        ("I. CÍM", "cim"),
        ("ÁLTALÁNOS RÉSZ", "resz"),
        # Invented wording with the shape of a numbered list, not taken from an Act.
        ("12. A példa alcíme", "alcim"),
        ("3. alfejezet", "alcim"),
        ("12. példafogalom: a próbához kitalált meghatározás", "aside"),
        ("4/B. Pfktv.: a példafogalmakról szóló kitalált törvény", "aside"),
        ("3. a kitalált pont szövege", "aside"),
        ("7. példamező:", "aside"),
        ("2. Kitalált mező neve:", "aside"),
        ("4. A kitalált felek ezt a próbamondatot írják alá.", "aside"),
        ("5. A felek kitalálják, hogy mi legyen a próba", "aside"),
        ("6. A kitalált példákról szóló 2099. évi I. törvény módosítása", "alcim"),
        ("2001. évi XC. törvény módosítása", "aside"),
    ]
    failed = 0
    for text, expected in chapter_cases:
        refs = cite_text(normalize(text), host, "9/a", "9", abbrev, False, False, inherited=parent)
        got = [ref.target_act for ref in refs if ref.target.startswith("fejezet:")]
        if got != expected:
            failed += 1
            print("FAIL chapter owners", text, got, "expected", expected)
    for text, kind in heading_cases:
        got = classify_heading(normalize(text))[0]
        if got != kind:
            failed += 1
            print("FAIL heading", text[:80])
            print("  got     ", got)
            print("  expected", kind)
    state: dict[str, str] = {}
    apply_headings(state, ["ELSŐ KÖNYV", "BEVEZETŐ RENDELKEZÉSEK"])
    if state.get("konyv") != "1 BEVEZETŐ RENDELKEZÉSEK":
        failed += 1
        print("FAIL title", state)
    # A slash may occur in a label or a title as well as between levels.
    headings = build_provisions(
        read_units(
            "## I. Fejezet\n## 24/B. Példa\n1. § X.\n"
            "## II. Fejezet\n## 24/B. Másik\n2. § Y.\n"
            "## 25. Minta A/B\n3. § Z.\n",
            False,
        ),
        "2099-I",
        False,
    )
    for label, expected in (
        ("alcim:24/B", ["fejezet:I/alcim:24/B Példa", "fejezet:II/alcim:24/B Másik"]),
        ("alcim:25", ["fejezet:II/alcim:25 Minta A/B"]),
        ("alcim:24", []),
        ("fejezet:II", ["fejezet:II"]),
    ):
        got = structural_hits(headings, label)
        if got != expected:
            failed += 1
            print("FAIL heading lookup", label, got, expected)
    units = read_units(
        normalize(
            "5. § Az 1. §-ban emlitett egyezmények szövege a következő:\n"
            "## I. CÍM\n"
            "Addig is tehát, mig a háború törvényeiről kimeritőbb törvénykönyv lesz alkotható.\n"
            "## 1. Czikk\n"
            "A Felek biztosítják, hogy e rész alkalmazandó.\n"
        ),
        False,
    )
    provs = build_provisions(units, "1913-XLIII", False)
    keys = [prov.key for prov in provs]
    if any("törvénykönyv" in key or key.startswith("cim:") or key.startswith("cikk:") for key in keys):
        failed += 1
        print("FAIL treaty buried", keys)
    if not any(prov.quoted and prov.key == "5" for prov in provs):
        failed += 1
        print("FAIL treaty not quoted", [(prov.key, prov.quoted) for prov in provs])
    titled = build_provisions(
        read_units(
            normalize("## XI. Fejezet\n## A FIATALKORÚAKRA VONATKOZÓ RENDELKEZÉSEK\n105. § Szöveg.\n"),
            False,
        ),
        "2012-C",
        False,
    )
    # A four-digit label can be a year in a citation or a genuine point number.
    for row, expected in [
        ("2099. évi II. törvény", ["act", "1"]),
        ("2099. Próba", ["act", "1", "1/n:2099"]),
    ]:
        parsed = build_provisions(read_units("1. § Bevezetés\n" + row, False), "2099-I", False)
        if [p.key for p in parsed] != expected or (len(expected) == 2 and row not in parsed[1].text):
            failed += 1
            print("FAIL year or point number", row)
    annexed = build_provisions(
        read_units(
            normalize(
                "9. § Kitalált szöveg.\n"
                "## Melléklet a kitalált törvényhez\n"
                "Kitalált fogalmak\n"
                "12. Kitalált sor, amely nem alcím\n"
                "## 13. Kitalált sor fejléccel\n"
            ),
            False,
        ),
        "2099-I",
        False,
    )
    if [prov.key for prov in annexed] != ["act", "9"]:
        failed += 1
        print("FAIL annex rows became provisions", [prov.key for prov in annexed])
    numbered = build_provisions(
        read_units(
            "5. § Kitalált rendelkezés.\n"
            "(1) Az első próbalista elemei\n"
            "a) Betűs példa a számok előtt.\n"
            "1. Első példa.\n"
            "a) Betűs példa két szám között.\n"
            "aa) További példa.\n"
            "2. Második példa.\n"
            "(2) A második próbalista elemei\n"
            "a) Új bekezdés betűs példája.\n"
            "1. Másik első példa.\n"
            "3. Harmadik példa.\n"
            "6. § Bekezdés nélküli kitalált lista.\n"
            "1. Új példa.\n"
            "(1) Kitalált bekezdés.\n"
            "1. Belső példa.\n"
            "5/A. § (1a) Kitalált lista.\n"
            "3. [Megjegyzés]\n"
            "20. Másik példa.\n"
            "6. CÍM\n"
            "PRÓBACÍM\n"
            "2099. évi I. törvény\n"
            "14. melléklet a kitalált törvényhez\n"
            "8. Cím a példa kedvéért.\n",
            False,
        ),
        "2099-I",
        False,
    )
    point_parents = {prov.key: prov.parent for prov in numbered if prov.kind in {"pont", "alpont"}}
    expected_parents = {
        "5/(1)/a": "5/(1)",
        "5/(1)/n:1": "5/(1)",
        "5/a": "5",
        "5/a/aa": "5/a",
        "5/(1)/n:2": "5/(1)",
        "5/(2)/a": "5/(2)",
        "5/(2)/n:1": "5/(2)",
        "5/(2)/n:3": "5/(2)",
        "6/n:1": "6",
        "6/(1)/n:1": "6/(1)",
        "5/A/(1a)/n:3": "5/A/(1a)",
        "5/A/(1a)/n:20": "5/A/(1a)",
        "5/A/n:6": "5/A",
        "5/A/n:14": "5/A",
        "5/A/(1a)/n:8": "5/A/(1a)",
    }
    if point_parents != expected_parents:
        failed += 1
        print("FAIL point parents", point_parents)
    numbering_cases = [
        (
            "7. § (1) Próba.\n9. Első példa.\n(4) Próba.\n9. Másik példa.\n(4) Ismétlés.\n9. Utolsó példa.",
            ["7/(1)/n:9", "7/n:9"],
        ),
        ("7. § A kitalált egyezmény hivatalos fordítása.\n(1) Próba.\n9. Példa.", ["7/n:9"]),
        ("7. § (1) Próba.\nArticle 1\nARTICLE 2\n9. Példa.", ["7/n:9"]),
        ("7. § (1) Próba.\n1. Cikk\n2. Cikk\n9. Példa.", ["7/n:9"]),
        ("7. § (1) Próba.\nI. Cikk\nII. Cikk\n9. Példa.", ["7/n:9"]),
        ("7. § (1) Próba.\nI. Cikk\n1. Cikk\n9. Példa.", ["7/(1)/n:9"]),
        ("7. § (1) Próba.\n1. Cikkhez\n2. Cikkhez\n9. Példa.", ["7/n:9"]),
        ("7. § (1) Próba.\n1. Cikk\nArticle 1\n1. Cikk\n9. Példa.", ["7/(1)/n:9"]),
        ("7. § (1) Próba.\n1. Cikk\nArticle 2\n9. Példa.", ["7/(1)/n:9"]),
        ("7. § (1) Próba.\nArticle 1\nArticle 2 applies here.\n9. Példa.", ["7/(1)/n:9"]),
        ("A) cikk (1) Próba.\n9. Példa.", ["cikk:A)/n:9"]),
    ]
    for text, expected in numbering_cases:
        provs = build_provisions(read_units(text, False), "2099-I", False)
        got = [prov.key for prov in provs if prov.kind == "pont" and prov.label == "9"]
        if got != expected:
            failed += 1
            print("FAIL numbered point scope", got, "expected", expected)
    numbered_act = Act(
        key="2099-I", title="", year=2099, roman="I", edition_date="", edition_njt="",
        amended_by="", njt_url="", path="", provs=numbered,
    )
    resolution_cases = [
        ("2099-I", "5. § 3. pontja", ("hit", "5/(2)/n:3")),
        ("2099-I", "5. § 1. pontja", ("ambiguous", "5/n:1")),
        ("2099-I", "6. § 1. pontja", ("hit", "6/n:1")),
        ("2099-I", "5. § (1) bekezdés 3. pontja", ("miss_prov", "5/(1)/n:3")),
        ("2099-I", "5. § 20. pontja", ("miss_prov", "5/n:20")),
        ("2099-I", "5/A. § 2. pontja", ("miss_prov", "5/A/n:2")),
        ("2099-II", "Mintatv. 5/A. § 3. pontja", ("hit_vacant", "5/A/(1a)/n:3")),
    ]
    for host, text, expected in resolution_cases:
        refs = cite_text(text, host, "9", "9", {"Mintatv": numbered_act.key}, False, False)
        got = [classify_ref(ref, {numbered_act.key: numbered_act}, {}) for ref in refs]
        if got != [expected]:
            failed += 1
            print("FAIL numbered point resolution", text, got, "expected", expected)
    hits = structural_hits(titled, "fejezet:XI")
    if hits != ["fejezet:XI A FIATALKORÚAKRA VONATKOZÓ RENDELKEZÉSEK"]:
        failed += 1
        print("FAIL fejezet title", hits)
    for act, section, bek, text, expected in cases:
        refs = cite_text(normalize(text), act, section, section, abbrev, False, False, bek)
        got = []
        for ref in refs:
            if ref.target_act == act:
                got.append(ref.target)
            else:
                got.append(f"{ref.target_act} {ref.target}")
        if got != expected:
            failed += 1
            print("FAIL", text)
            print("  got     ", got)
            print("  expected", expected)
    def synthetic_act(key: str, text: str) -> Act:
        year, roman = key.split("-", 1)
        return Act(
            key=key, year=int(year), roman=roman, title="", edition_date="", edition_njt="",
            amended_by="", njt_url="", path="", provs=build_provisions(read_units(text, False), key, False),
        )

    # A titleless key cannot win an otherwise ambiguous label lookup.
    repeated = synthetic_act("2099-I", "## 3. CÍM\n1. § X.\n## 3. CÍM MINTA\n2. § X.\n"
                                      "## 4. CÍM\n3. § X.\n## 5. CÍM PÉLDA\n4. § X.")
    for label, expected in (
        ("3. Cím", ("ambiguous", "cim:3")),
        ("4. Cím", ("hit", "cim:4")),
        ("5. Cím", ("hit", "cim:5 PÉLDA")),
        ("6. Cím", ("miss_prov", "cim:6")),
    ):
        refs = cite_text(label, repeated.key, "1", "1", {}, False, False)
        got = [classify_ref(r, {repeated.key: repeated}, {}) for r in refs]
        if got != [expected]:
            failed += 1
            print("FAIL titleless heading", label, got, expected)

    # Resolve a short two-letter reference only inside its stated container.
    nested = synthetic_act("2099-I", "3. §\na) A\naa) Első\nab)\nb) B\n"
                                     "4. § (1) A\nc) C\nca) Első\ncs) Második\n"
                                     "(2) B\nc) C\nca) Másik\n"
                                     "5. § (1) X\nb) B\naa) Más szülő\n"
                                     "6. § (1) X\na) A\naa) Egy\nb) B\naa) Kettő")
    short_subpoints = [
        ("3. § aa) alpontja", ("hit", "3/a/aa")),
        ("3. § ab) pontja", ("hit_vacant", "3/a/ab")),
        ("3. § ac) pontja", ("miss_prov", "3/ac")),
        ("4. § (1) bekezdés ca) pontja", ("hit", "4/(1)/c/ca")),
        ("4. § (2) bekezdés ca) alpontja", ("hit", "4/(2)/c/ca")),
        ("4. § ca) alpontja", ("miss_prov", "4/ca")),
        ("4. § (3) bekezdés ca) alpontja", ("miss_prov", "4/(3)/ca")),
        ("4. § (1) bekezdés cs) pontja", ("miss_prov", "4/(1)/cs")),
        ("5. § (1) bekezdés aa) pontja", ("miss_prov", "5/(1)/aa")),
        ("6. § (1) bekezdés aa) pontja", ("ambiguous", "6/(1)/aa")),
    ]
    for text, expected in short_subpoints:
        refs = cite_text(text, nested.key, "9", "9", {}, False, False)
        got = [classify_ref(ref, {nested.key: nested}, {}) for ref in refs]
        if got != [expected]:
            failed += 1
            print("FAIL short subpoint", text, got, expected)

    one_list = synthetic_act("2099-I", "3. § (1) A\na) Alfa\nb) Béta\nc)\n(2) Z\n"
                                       "4. § (1) A\na) Első\n(2) B\nb) Másik\n"
                                       "5. § Lista\na) Első\n(1) A\nb) Másik\n"
                                       "6. § (2) A\na) A\nb) B\n"
                                       "7. § (1) X\na) A\n(2) B\na) A")
    short_points = [
        ("3. § a) pontja", [("hit", "3/(1)/a")]),
        ("3. § a)–c) pontja", [("hit", "3/(1)/a"), ("hit", "3/(1)/b"), ("hit_vacant", "3/(1)/c")]),
        ("3. § a) és d) pontja", [("miss_prov", "3/a"), ("miss_prov", "3/d")]),
        ("3. § (2) bekezdés a) pontja", [("miss_prov", "3/(2)/a")]),
        ("4. § a) pontja", [("miss_prov", "4/a")]),
        ("5. § b) pontja", [("miss_prov", "5/b")]),
        ("6. § a) és b) pontja", [("hit", "6/(2)/a"), ("hit", "6/(2)/b")]),
        ("7. § a) pontja", [("miss_prov", "7/a")]),
        ("a) pontja", [("miss_prov", "3/a")]),
    ]
    for text, expected in short_points:
        refs = cite_text(normalize(text), one_list.key, "3", "3", {}, False, False)
        got = [classify_ref(ref, {one_list.key: one_list}, {}) for ref in refs]
        if got != expected:
            failed += 1
            print("FAIL short point", text, got, expected)

    # Provide real index collisions, including an interior key for the suffixed range.
    host = synthetic_act("2099-I", "23. §\n(1) Alfa\na) Alfa\n24. § Alfa\n25. § Alfa\n"
                                    "63/A. § Alfa\n63/B. § Alfa\n63/C. § Alfa")
    other = synthetic_act("2099-II", "2. § Alfa\n24. § Beta")
    ptk = synthetic_act("2013-V", "24. § Gamma")
    decree_acts = {act.key: act for act in (host, other, ptk)}
    decree_cases = [
        ("Korm. rendelet 23. § (1) bekezdés a) pontja", False, [("outside", "23/(1)/a")]),
        ("kOrM.\tRENDELET 63/A . §", False, [("outside", "63/A")]),
        ("Korm. rendelet 23. és 24. §", False, [("outside", "23"), ("outside", "24")]),
        ("Korm. rendelet 23-25. §", False, [("outside", "23"), ("outside", "24"), ("outside", "25")]),
        ("Korm. rendelet 63/A-63/C. §", False, [("outside", "63/A"), ("outside", "63/C")]),
        ("Korm. rendelet 23. §, a 2099. évi II. törvény 2. §", False, [("outside", "23"), (other.key, "2")]),
        ("Korm. rendelet 23. § és e törvény 24. §", False, [("outside", "23"), (host.key, "24")]),
        ("A Korm. rendelethez kapcsolódik e törvény 24. §-a", False, [(host.key, "24")]),
        ("Korm. rendelet 23. §", True, [("quoted", "23")]),
    ]
    for text, quoted, expected in decree_cases:
        host.refs = cite_text(normalize(text), host.key, "1", "1", {}, quoted, False)
        explode_ranges([host, other])
        got = []
        for ref in host.refs:
            status, key = classify_ref(ref, decree_acts, {})
            got.append((ref.target_act if status == "hit" else status, key))
        if got != expected:
            failed += 1
            print("FAIL decree", text)
            print("  got     ", got)
            print("  expected", expected)

    # Mixed point lists can leave a later paragraph to the bare-paragraph pass.
    # Its owner and source snippet must still come from the listed decree section.
    lists = [
        ("11. § 2-3. pontja szerinti, 12. § (1) bekezdése szerinti, "
         "13. § (4) bekezdés 2-3. pontja szerinti példa.",
         ["11/n:2", "11/n:3", "12/(1)", "13/(4)/n:2", "13/(4)/n:3"]),
        ("11. § (1) bekezdése szerinti, 13. § (4) bekezdés 2-3. pontja, "
         "4. pont b) alpontja, (5) bekezdés 2-4. pontja és (6) bekezdése szerinti példa.",
         ["11/(1)", "13/(4)/n:2", "13/(4)/n:3", "13/(5)/n:2", "13/(5)/n:3", "13/(5)/n:4", "13/(6)"]),
    ]
    for tail, expected in lists:
        refs = cite_text(normalize("Korm. rendelet " + tail), host.key, "1", "1", abbrev, False, False)
        got = [classify_ref(ref, decree_acts, {}) for ref in refs]
        if got != [("outside", key) for key in expected] or any(
            "Korm." in ref.raw for ref in refs if not ref.target.startswith("11/")
        ):
            failed += 1
            print("FAIL decree list", tail, got)

    # The second section belongs to the decree only across a complete citation list.
    stops = [
        ("alapján dönt a hatóság a kérelem szerinti,", host.key),
        ("szerinti, a 2099. évi II. törvény", other.key),
        ("szerinti, Ptk.", ptk.key),
        ("szerinti.", host.key), ("szerinti;", host.key), (",", host.key),
    ]
    for bridge, expected_act in stops:
        text = f"Korm. rendelet 23. § {bridge} 24. § szerinti példa."
        refs = cite_text(normalize(text), host.key, "1", "1", abbrev, False, False)
        got = [(r.target_act, classify_ref(r, decree_acts, {})) for r in refs]
        if got != [("", ("outside", "23")), (expected_act, ("hit", "24"))]:
            failed += 1
            print("FAIL decree list boundary", text, got)

    # Only the name immediately before a section number supplies this owner.
    avt_cases = [
        ("Avt. 29. § (1) bekezdés", {}, [("2017-CLIII", "29/(1)")]),
        ("Avt. 4–6. §", {}, [("2017-CLIII", str(n)) for n in (4, 5, 6)]),
        ("Avt. 4. és 6. §", {}, [("2017-CLIII", "4"), ("2017-CLIII", "6")]),
        ("Rövid név: Avt.", {}, []),
        ("a kitalált törvény (a továbbiakban: Avt.) 17. §", {}, [("2099-I", "17")]),
        ("az Avt. szerint alkalmazandó 17. §", {}, [("2099-I", "17")]),
        ("Mavt. 29. §", {}, [("2099-I", "29")]),
        ("Avt. 29. §", {"Avt": "2099-II"}, [("2099-II", "29")]),
    ]
    for text, names, expected in avt_cases:
        refs = cite_text(normalize(text), "2099-I", "1", "1", names, False, False)
        got = [(r.target_act, r.target) for r in refs]
        if got != expected:
            failed += 1
            print("FAIL Avt citation", text, got, expected)

    text = "1. § A 2099. évi II. törvény (a továbbiakban: Avt.).\n2. § Az Avt. 29. §-a."
    host = Act(key="2099-I", title="", year=2099, roman="I", edition_date="", edition_njt="",
               amended_by="", njt_url="", path="", provs=build_provisions(read_units(text, False), "2099-I", False))
    # With a conflict in this Act, the official fallback must remain inactive.
    cite_act(host, {})
    local_refs = [r for r in host.refs if r.site == "2" and r.target == "29"]
    if len(local_refs) != 1 or local_refs[0].target_act == "2017-CLIII":
        failed += 1
        print("FAIL local declaration did not suppress the official short name")
    # The same two-part short name can designate different Acts in different hosts.
    definition = "2099. évi II. törvény (a továbbiakban: Példa. tv.)"
    other = "2099. évi III. törvény (a továbbiakban: Példa. tv.)"
    local_cases = [
        (definition, "Példa. tv. 7. §", [("2099-II", "7")]),
        (other, "Példa. tv. 7. §", [("2099-III", "7")]),
        (definition, "Példa. tv. 7–8. §", [("2099-II", "7"), ("2099-II", "8")]),
        (definition, "Példa. tv. 7. és 8. §", [("2099-II", "7"), ("2099-II", "8")]),
        (definition, "Példa. tv. 7. § és a 8. §", [("2099-II", "7"), ("2099-I", "8")]),
        (definition, "Példa. tv. szerint a 7. §", [("2099-I", "7")]),
        (definition, "MásPélda. tv. 7. §", [("2099-I", "7")]),
        (definition + " " + other, "Példa. tv. 7. §", [("2099-I", "7")]),
        (definition + " " + definition, "Példa. tv. 7. §", [("2099-II", "7")]),
        ("Példa törvény (a továbbiakban: Példa. tv.)", "Példa. tv. 7. §", [("2099-I", "7")]),
        (definition.replace("továbbiakban:", "továbbiakban együtt:"), "Példa. tv. 7. §", [("2099-I", "7")]),
        ("", "Példa. tv. 7. §", [("2099-I", "7")]),
    ]
    for declaration, citation, expected in local_cases:
        units = read_units(f"1. § A {declaration}\n2. § {citation}", False)
        host.provs = build_provisions(units, host.key, False)
        cite_act(host, {})
        got = [(r.target_act, r.target) for r in host.refs if r.site == "2"]
        if got != expected:
            failed += 1
            print("FAIL local short name", declaration, citation, got, expected)
    # Single-token names need a unique local declaration before this use.
    first = "2099. évi II. törvény (a továbbiakban: Ptv.)"
    second = "2099. évi III. törvény (a továbbiakban: Ptv.)"
    local_names = [
        (f"1. § {first}\n2. § Ptv. 7. §", {}, "2099-II"),
        (f"1. § {second}\n2. § Ptv. 7. §", {}, "2099-III"),
        (f"1. § {first}\n2. § Ptv. 7. §", {"Ptv": "2099-IV"}, "2099-IV"),
        (f"1. § {first}\n2. § Ptv. 7. §\n3. § {second}", {}, "2099-I"),
        (f"1. § Ptv. 7. §\n2. § {first}", {}, "2099-I"),
        (f"1. § Ptv. 7. §, majd {first}", {}, "2099-I"),
        (f"1. § {first} után Ptv. 7. §", {}, "2099-II"),
        (f"1. § {first}\n2. § Ptv. szerint a 7. §", {}, "2099-I"),
        (f"1. § {first}\n2. § MásPtv. 7. §", {}, "2099-I"),
        (f"1. § {first}\n2. § Közös (a továbbiakban együtt: Ptv.)\n3. § Ptv. 7. §", {}, "2099-I"),
        (f"1. § {first}\n2. § 2099. évi III. törvény 6. § és Ptv. 7. §", {}, "2099-II"),
        ("1. § Bevezetés\n2. § Ptv. 7. §", {}, "2099-I"),
        (f"1. § {first}\n2. § 2099. évi III. törvény (A továbbiakban: Ptv.)\n3. § Ptv. 7. §", {}, "2099-I"),
        (f"1. § {first}\n2. § 2099. évi III. törvény (a továbbiakban - Ptv.)\n3. § Ptv. 7. §", {}, "2099-I"),
        (f"1. § {first}\n2. § Közös (A TOVÁBBIAKBAN EGYÜTT: Ptv.)\n3. § Ptv. 7. §", {}, "2099-I"),
        (f"1. § {first}\n2. § régi Ptv. 7. §", {}, "2099-I"),
        (f"1. § {first}\n2. § új Ptv. 7. §", {}, "2099-I"),
        (f"1. § {first}\n2. § 2099. évi III. törvény (a továbbiakban: Zöld Ptv.)\n3. § Zöld Ptv. 7. §", {}, "2099-I"),
        (f"1. § {first}\n2. § 2099. évi III. törvény (a továbbiakban: Zöld Ptv.)\n3. § Ptv. 7. §", {}, "2099-II"),
    ]
    for source, mapping, expected in local_names:
        example = synthetic_act("2099-I", source)
        cite_act(example, mapping)
        got = [r.target_act for r in example.refs if r.target == "7"]
        if got != [expected]:
            failed += 1
            print("FAIL host-local name", source, got, expected)
    # A singular paragraph and letter can introduce an explicit subpoint.
    children = [
        ("(2) bekezdés a) pont aa) alpontja", ["(2)/a/aa"]),
        ("(2) bekezdés a) pont aa) és ac) alpontjai", ["(2)/a/aa", "(2)/a/ac"]),
        ("(2) bekezdés a) pont aa)-ac) alpontjai", ["(2)/a/aa", "(2)/a/ab", "(2)/a/ac"]),
        ("(2) bekezdés a) pont aa), ac)-ad) alpontjai", ["(2)/a/aa", "(2)/a/ac", "(2)/a/ad"]),
        ("(2) bekezdés A) pont AA) ALPONTJA", ["(2)/a/aa"]),
        ("(2) bekezdés a) és b) pont aa) alpontja", ["(2)/a", "(2)/b"]),
        ("(2) bekezdés a)-c) pont aa) alpontja", ["(2)/a", "(2)/b", "(2)/c"]),
        ("(1) és (2) bekezdés a) pont aa) alpontja", ["(1)/a", "(2)/a"]),
        ("(2) bekezdés a) pont aa) pontja", ["(2)/a"]),
        ("(2) bekezdés 3. pont a) pont aa) alpontja", ["(2)/n:3/a"]),
        ("(2) bekezdés a) pont ba) alpontja", ["(2)/a"]),
        ("(2) bekezdés a) pont aa) és ba) alpontja", ["(2)/a"]),
        ("(2) bekezdés a) pont aa) alpontja és (3) bekezdés b) pontja", ["(2)/a/aa", "(3)/b"]),
        ("a) pont aa) alpontja", ["a"]),
    ]
    for tail, labels in children:
        result = cite_text("12. § " + tail, "2099-I", "1", "1", {}, False, False)
        got = [r.target for r in result]
        expected = ["12/" + label for label in labels]
        if got != expected:
            failed += 1
            print("FAIL explicit subpoint", tail, got, expected)
    # A finite point explicitly selects provisions of a locally defined Act.
    lead = "a Ptv. rendelkezései közül a "
    two = "4. §, 8. §"
    local_lists = [
        (lead + two, ["2099-II", "2099-II"]),
        (lead + "3-4. §, 6/A. § és a 9. §", ["2099-II"] * 4),
        (lead + "2. § (1) bekezdése, " + "3. §, " * 40 + "9. §", ["2099-II"] * 42),
        (lead + "4. §, másik mondat. A 8. §", ["2099-I", "2099-I"]),
        (lead + "4. §, e törvény 8. §", ["2099-I", "2099-I"]),
        (lead + "4. §, Mtv. 8. §", ["2099-I", "2099-I"]),
        (lead + "4. §, 2098. évi II. törvény 8. §", ["2099-I", "2098-II"]),
        (lead + "4. §; 8. §", ["2099-I", "2099-I"]),
        ("a Ptv. szerint a " + two, ["2099-I", "2099-I"]),
        (lead + "4. §, 8. § és e §", ["2099-I", "2099-I", "2099-I"]),
    ]
    for body, expected in local_lists:
        example = synthetic_act("2099-I", f"1. § {first}\n2. § (1) Lista\na) {body}")
        cite_act(example, {})
        got = [r.target_act for r in example.refs if r.site == "2/(1)/a"]
        if got != expected:
            failed += 1
            print("FAIL explicit selection list", body[:45], got, expected)
    # Only an uninterrupted enumeration may carry a short name past its first section.
    qualified_lists = [
        ("Ptv. 3. §, 5. §", ["2099-II"] * 2),
        ("Ptv. 3. §, 5-7. §-a, 11. §", ["2099-II"] * 5),
        ("Ptv. 3. §, 5. és 6. §-a, 11. §", ["2099-II"] * 4),
        ("Ptv. 3. § (2) bekezdés, 5. §, valamint a 9. §", ["2099-II"] * 3),
        ("Ptv. 4. §, " + "7. §, " * 40 + "8. §", ["2099-II"] * 42),
        ("Ptv. 4. §. Az 5. §", ["2099-II", "2099-I"]),
        ("Ptv. 4. §; 5. §", ["2099-II", "2099-I"]),
        ("Ptv. 4. § és e törvény 5. §", ["2099-II", "2099-I"]),
        ("Ptv. 4. §, Ktv. 5. §, 7. §", ["2099-II", "2099-III", "2099-III"]),
        ("MásPtv. 3. §, 5. §", ["2099-I", "2099-I"]),
    ]
    for body, expected in qualified_lists:
        another = "2099. évi III. törvény (a továbbiakban: Ktv.)"
        example = synthetic_act("2099-I", f"1. § {first}\n2. § {another}\n3. § {body}")
        cite_act(example, {})
        got = [r.target_act for r in example.refs if r.site == "3"]
        if got != expected:
            failed += 1
            print("FAIL abbreviated section list", body[:50], got, expected)
    # Coordinated subpoints have separate parents and share the preceding paragraph.
    lead = "12. § (2) bekezdés a) pont ab) alpontja"
    next_child = "b) pont bc) alpontja"
    siblings = [
        (" és " + next_child, ["12/(2)/b/bc"]),
        (" vagy " + next_child, ["12/(2)/b/bc"]),
        (" valamint a " + next_child, ["12/(2)/b/bc"]),
        (" és\n" + next_child, ["1/b"]),
        (" és b) pont\nbc) alpontja", ["1/b"]),
        (" és b) pont ba) és cb) alpontja", ["1/b"]),
        (" és b) pont bc) pontja", ["1/b"]),
        (", " + next_child, ["12/(2)/b/bc"]),
        (" és a " + next_child, ["12/(2)/b/bc"]),
        (", b) pont ba)-bc) alpontja és c) pont ca) alpontja",
         ["12/(2)/b/ba", "12/(2)/b/bb", "12/(2)/b/bc", "12/(2)/c/ca"]),
        (" és " + next_child + " és (3) bekezdés a) pontja", ["12/(2)/b/bc", "12/(3)/a"]),
        (" és b) pont ca) alpontja", ["1/b"]),
        (" és b) pontja", ["1/b"]),
        (". A " + next_child, ["1/b"]),
        ("; " + next_child, ["1/b"]),
        (" és 13. § (1) bekezdés " + next_child, ["13/(1)/b/bc"]),
    ]
    for tail, extra in siblings:
        refs = cite_text(lead + tail, "2099-I", "1", "1", {}, False, False)
        got = [r.target for r in refs]
        if got != ["12/(2)/a/ab", *extra]:
            failed += 1
            print("FAIL coordinated subpoints", tail, got, extra)
    # The named Acts inside an amending title do not own the following host list.
    nested_title = "az 2098. évi II. törvény és egyes törvények módosításáról szóló "
    host_lead = "E törvénynek " + nested_title
    instrument = "2097. évi III. törvénnyel megállapított "
    single = "40. § (4) bekezdése"
    host, nested = "2099-I", "2098-II"
    title_cases = [
        (host_lead + instrument.rstrip() + ", " + single, [host]),
        (host_lead + instrument.rstrip() + ", " + single + ", 41. §-a", [host] * 2),
        (host_lead + instrument.rstrip() + "; " + single, [nested]),
        (host_lead + instrument.rstrip() + ". " + single, [nested]),
        ("„" + host_lead + instrument + single + "”", [nested]),
        ("E törvénynek „" + nested_title + "” " + instrument + single, [nested]),
        (host_lead + instrument + single + " és 2095. évi VI. törvény 11. §-a",
         [host, "2095-VI"]),
        (host_lead + instrument + single, [host]),
        ("Az ügyben az e törvénynek " + nested_title + instrument + single, [host]),
        (host_lead + instrument + single + ", 41. §-a és 42. §-a", [host] * 3),
        (host_lead + instrument + "40-42. §-a", [host] * 3),
        (host_lead + instrument + "40. és 41. §-a", [host] * 2),
        (host_lead + instrument + single + ", a 2095. évi VI. törvény 12. §-a",
         [host, "2095-VI"]),
        (host_lead + instrument + single + ", a Ztv. 11. §-a", [host, "2094-V"]),
        (nested_title + instrument + single, [nested]),
        ("Más törvénynek " + nested_title + instrument + single, [nested]),
        ("E törvénynek a címe. " + nested_title + instrument + single, [nested]),
        ("E törvénynek az 1. §-a, " + nested_title + instrument + single, [host, nested]),
        ("E törvénynek a címe; " + nested_title + instrument + single, [nested]),
        ("E törvénynek a címe\n" + nested_title + instrument + single, [nested]),
        (host_lead + "2097. évi III. törvény " + single, ["2097-III"]),
        (host_lead + instrument + "a 2095. évi VI. törvény " + single, ["2095-VI"]),
        (host_lead + "2097. évi III. törvénnyel módosított " + single, [nested]),
        ("E törvénynek az 2098. évi II. törvény " + single, [nested]),
    ]
    for text, expected in title_cases:
        refs = cite_text(text, host, "9", "9", {"Ztv": "2094-V"}, False, False)
        got = [r.target_act for r in refs if "§" in r.raw]
        if got != expected:
            failed += 1
            print("FAIL amending title", text, got, expected)
    quoted_title = cite_text(host_lead + instrument + single, host, "9", "9", {}, True, False)
    if [r.target_act for r in quoted_title if "§" in r.raw] != [nested]:
        failed += 1
        print("FAIL amending title inside quoted material")
    # The uppercase suffix belongs to the section, even without a paragraph.
    source_sites = [
        ("76/A/d", "pont", "76/A"),
        ("76/A/d/da", "alpont", "76/A"),
        ("5:76/B/c", "pont", "5:76/B"),
        ("76/A/(1)/d", "pont", "76/A"),
        ("76/A/n:1", "pont", "76/A"),
        ("76/a", "pont", "76"),
        ("76/a/ab", "alpont", "76"),
        ("76/A", "szakasz", "76/A"),
    ]
    for key, kind, expected in source_sites:
        site = Prov(key, kind, key.rpartition("/")[0], False, False, "", "")
        got = site_section(site)
        if got != expected:
            failed += 1
            print("FAIL source section", key, got, expected)
    group = Prov("76/A/d", "pont", "76/A", False, False, "Az a)-c) pontban.", "d")
    example = Act("2099-I", "", 2099, "I", "", "", "", "", "", [group])
    cite_act(example, {})
    if [r.target for r in example.refs] != ["76/A/a", "76/A/b", "76/A/c"]:
        failed += 1
        print("FAIL relative points under suffixed section", [r.target for r in example.refs])
    # A comma may introduce a conjunction between labels before the point noun.
    joined = [
        ("a), illetve b) pontja", ["a", "b"]),
        ("a), valamint c) pontja", ["a", "c"]),
        ("c), továbbá d) pontja", ["c", "d"]),
        ("a), illetve a b) pontja", ["a", "b"]),
        ("a)-c), illetve f)-h) pontjában", ["a", "b", "c", "f", "g", "h"]),
        ("a), b), illetve d) és e) pontja", ["a", "b", "d", "e"]),
        ("a), vagy c) pontja", ["a", "c"]),
        ("a), és a c) pontja", ["a", "c"]),
        ("a) pont aa), illetve ab) alpontja", ["a/aa", "a/ab"]),
        ("a) pont aa)-ab), valamint ad) alpontja", ["a/aa", "a/ab", "a/ad"]),
    ]
    for body, labels in joined:
        text = "12. § (2) bekezdés " + body
        refs = cite_text(text, "2099-I", "1", "1", {}, False, False)
        if [r.target for r in refs] != ["12/(2)/" + key for key in labels]:
            failed += 1
            print("FAIL letter connector", body, [r.target for r in refs])
    boundaries = [
        "a), a szöveg b) pontja",
        "a); illetve b) pontja",
        "a). A b) pontja",
        "a), illetve\nb) pontja",
        "a), illetve az előző b) pontja",
    ]
    for body in boundaries:
        text = "12. § (2) bekezdés " + body
        refs = cite_text(text, "2099-I", "1", "1", {}, False, False)
        if [r.target for r in refs] != ["12/(2)", "1/b"]:
            failed += 1
            print("FAIL letter boundary", body, [r.target for r in refs])
    # Do not let the last character of a parenthesized word swallow
    # a real point after the comma.
    for body, label in (("(szakasz), valamint a b) pontban", "b"),
                        ("(hely), és a d) pont", "d"),
                        ("(tétel), illetve az e) pont", "e")):
        refs = cite_text(body, "2099-I", "1", "1", {}, False, False)
        if [r.target for r in refs] != ["1/" + label]:
            failed += 1
            print("FAIL word ending before point", body, [r.target for r in refs])
    # Synthetic decimal definition rows can be typeset as Markdown headings.
    dotted_cases = [
        ("5. §\n1. Első\n## 1.1. Rész\n## 1.2. Másik\n2. Második",
         ["5/n:1", "5/n:1.1", "5/n:1.2", "5/n:2"]),
        ("5. §\n1. Első\n## 1.1. A 6. §\n## 1.2. B\n2. Második\n3. Lista\na) A\nb) B\n4. Új\na) C\nb) D",
         ["5/n:1", "5/n:1.1", "5/n:1.2", "5/n:2", "5/n:3", "5/n:3/a", "5/n:3/b", "5/n:4", "5/n:4/a", "5/n:4/b"]),
        ("5. §\n1. Első\n## 2.1. Másik\n2. Második", ["5/n:1"]),
        ("5. §\n1. Első\n## 1.2. Másik\n2. Második", ["5/n:1"]),
        ("5. §\n1. Első\n## 1.1. A\n## 1.2. B\n3. Harmadik", ["5/n:1"]),
        ("5. §\n1. Első\n## 1.1. A\n## 1.2. B\n6. § Másik", ["5/n:1"]),
        ("5. §\n1. Első\n## Melléklet\n## 1.1. A\n## 1.2. B\n2. Második", ["5/n:1"]),
        ("## 1.1. Cím\n## 1.2. Cím\n5. § Első", []),
    ]
    dotted_cases.extend([
        ("5. § Lista\n1. A\n1.1. B\n1.2. C\na) D\nb) E\n2. F",
         ["5/n:1", "5/n:1.1", "5/n:1.2", "5/n:1.2/a", "5/n:1.2/b", "5/n:2"]),
        ("5. § Lista\n1. A\n1.1. B\n1.2. C\n2.\n3. D",
         ["5/n:1", "5/n:1.1", "5/n:1.2", "5/n:2", "5/n:3"]),
        ("5. § Lista\n1. A\n1.1. B\n1.2. C\n1.2. D\n2. E", ["5/n:1", "5/n:2"]),
        ("5. § Lista\n1. A\n1.1. B\n1.3. C\n2. E", ["5/n:1", "5/n:2"]),
        ("5. § Lista\n1. A\n1.1. B\n1.2. C\n1.2.1. D\n2. E", ["5/n:1", "5/n:2"]),
        ("5. § Lista\n1. A\n1.1. B\n1.2. C\n2. E\n1. F", ["5/n:1", "5/n:2"]),
        ("5. § Lista\n1. A\n1.1. B\n1.2. C\n3. E", ["5/n:1", "5/n:3"]),
        ("5. § Lista\n1. A\n1.1. B\n1.2. C", ["5/n:1"]),
        ("5. § Lista\nI. cikk\n1. A\n1.1. B\n1.2. C\n2. D", []),
    ])
    for source, expected in dotted_cases:
        items = build_provisions(read_units(source, False), "2099-I", False)
        got = [p.key for p in items if p.key.startswith("5/")]
        if got != expected:
            failed += 1
            print("FAIL dotted definition rows", source, got, expected)
    tree = build_provisions(read_units("5. § Lista\n1. A\n1.1. B\n1.2. C\na) D\naa) F\n2.\n3. E", False),
                            "2099-I", False)
    by_key = {p.key: p for p in tree}
    if not (by_key["5/n:1.2"].parent == "5/n:1" and by_key["5/n:1.2/a"].parent == "5/n:1.2"
            and by_key["5/n:1.2/a/aa"].parent == "5/n:1.2/a" and by_key["5/n:2"].vacant):
        failed += 1
        print("FAIL decimal hierarchy or vacant point")
    # Reusing a matcher must never reuse the previous Act mapping.
    mutable = {"Példa": "2099-II"}
    for owner in ("2099-II", "2099-III"):
        mutable["Példa"] = owner
        if last_act_in("Példa. ", "2099-I", mutable) != owner:
            failed += 1
            print("FAIL stale abbreviation owner")
    mutable["Példa.h"] = "2099-IV"
    if last_act_in("Példa.h. ", "2099-I", mutable) != "2099-IV":
        failed += 1
        print("FAIL stale abbreviation pattern")
    definition = "2099. évi II. törvény (a\u00a0továbbiakban: Példa.)"
    if list(abbrev_declarations(definition, "2099-I")) != [("Példa", "2099-II")]:
        failed += 1
        print("FAIL normalized abbreviation declaration")
    if failed:
        raise SystemExit(f"{failed} golden cases failed")
    print(
        f"golden ok ({len(cases)} citation cases, {len(resolution_cases)} resolution cases, "
        f"{len(numbering_cases)} numbering cases, {len(chapter_cases)} chapter cases, "
        f"{len(heading_cases)} heading cases, {len(decree_cases) + len(lists) + len(stops)} decree cases, "
        f"{len(avt_cases) + 1} Avt cases, {len(local_cases)} local short name cases, "
        f"{len(dotted_cases) + 1} dotted list cases, 2 year cases, {len(short_subpoints)} short subpoint cases, 4 abbreviation checks, {len(long_lists)} long list cases, {len(short_points)} short point cases, {len(local_names)} local name cases, {len(children)} explicit subpoint cases, {len(local_lists)} selection lists, {len(qualified_lists)} abbreviated lists, 4 titleless heading cases, {len(siblings)} sibling cases, {len(title_cases) + 1} amending titles, {len(source_sites)+1} source sections, {len(joined)+len(boundaries)+3} point connectors)"
    )


def emit(only: set[str] | None) -> None:
    if not SNAPSHOT_DIR.is_dir():
        raise SystemExit(f"missing snapshot at {SNAPSHOT_DIR}; see REPRODUCE.md")
    print("loading", SNAPSHOT_DIR)
    acts, abbrev = load_corpus(SNAPSHOT_DIR, only)
    acts.sort(key=act_sort_key)
    by_key = {act.key: act for act in acts}
    keys_of = {act.key: [prov.key for prov in act.provs] for act in acts}
    index_of = {act.key: {key: pos for pos, key in enumerate(keys)} for act, keys in ((a, keys_of[a.key]) for a in acts)}
    act_pos = {act.key: pos for pos, act in enumerate(acts)}
    n_acts = len(acts)

    rows = []
    editions = []
    unresolved_rows = []
    ambiguous_rows = []
    totals: Counter[str] = Counter()
    for act in acts:
        counts: Counter[str] = Counter()
        lean_refs = []
        faults = []
        for ref in act.refs:
            status, target = classify_ref(ref, by_key, {})
            counts[status] += 1
            if status not in {"hit", "hit_vacant", "miss_prov", "miss_act"}:
                if status == "ambiguous" and len(ambiguous_rows) < 400:
                    ambiguous_rows.append(
                        {"act": act.key, "site": ref.site, "target": target, "raw": ref.raw}
                    )
                continue
            if status in {"hit", "hit_vacant"}:
                pos_act = act_pos[ref.target_act]
                pos_prov = index_of[ref.target_act][target]
            elif status == "miss_prov":
                pos_act = act_pos[ref.target_act]
                pos_prov = len(keys_of[ref.target_act])
            else:
                pos_act = n_acts
                pos_prov = 0
            item = {
                "site": ref.site,
                "targetAct": ref.target_act,
                "target": target,
                "actPos": pos_act,
                "provPos": pos_prov,
            }
            lean_refs.append(item)
            if status.startswith("miss"):
                faults.append(item)
                unresolved_rows.append(
                    {
                        "act": act.key,
                        "site": ref.site,
                        "targetAct": ref.target_act,
                        "target": target,
                        "status": status,
                        "raw": ref.raw,
                        "edition": act.edition_date,
                    }
                )
        totals.update(counts)
        rows.append({"act": act, "counts": counts, "refs": lean_refs, "faults": faults})
        editions.append(
            {
                "act": act.key,
                "title": cap_text(act.title, ACT_TITLE_CAP),
                "editionDate": act.edition_date,
                "njtTimeState": act.edition_njt,
                "amendedBy": cap_text(act.amended_by, ACT_TITLE_CAP),
                "njtUrl": act.njt_url,
                "provisions": len(act.provs),
                "refs": len(act.refs),
                **{f"n_{name}": counts.get(name, 0) for name in (
                    "hit", "hit_vacant", "miss_prov", "miss_act", "ambiguous", "quoted", "outside"
                )},
            }
        )

    write_lean(acts, rows)
    results = ROOT / "results"
    results.mkdir(exist_ok=True)
    (results / "editions.jsonl").write_text(
        "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in editions),
        encoding="utf-8",
    )
    (results / "unresolved.jsonl").write_text(
        "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in unresolved_rows),
        encoding="utf-8",
    )
    (results / "ambiguous.jsonl").write_text(
        "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in ambiguous_rows),
        encoding="utf-8",
    )
    summary = {
        "snapshot": {
            "repo": SOURCE_REPO,
            "commit": SNAPSHOT_SHA,
            "committerDate": SNAPSHOT_COMMITTER,
            "note": "Lexifina's record of NJT consolidated text. This repository does not copy the prose.",
        },
        "acts": len(acts),
        "provisions": sum(len(act.provs) for act in acts),
        "references": sum(len(act.refs) for act in acts),
        "byStatus": dict(totals),
        "resolved": totals.get("hit", 0) + totals.get("hit_vacant", 0),
        "resolvedVacant": totals.get("hit_vacant", 0),
        "unresolvedProvision": totals.get("miss_prov", 0),
        "unresolvedAct": totals.get("miss_act", 0),
        "ambiguous": totals.get("ambiguous", 0),
        "quoted": totals.get("quoted", 0),
        "abbreviations": len(abbrev),
        "inLean": sum(len(row["refs"]) for row in rows),
    }
    (results / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (ROOT / "data").mkdir(exist_ok=True)
    (ROOT / "data" / "SOURCE.json").write_text(
        json.dumps(summary["snapshot"], ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    problems = check_tree(ROOT)
    if problems:
        print(f"check_keys failed ({len(problems)} shown)")
        for problem in problems:
            print(problem)
        raise SystemExit(1)
    print("check_keys ok")
    print(json.dumps(summary, ensure_ascii=False, indent=2))


def array_literal(items: list[str], indent: str = "  ") -> str:
    if not items:
        return "#[]"
    lines = ["#["]
    for item in items:
        lines.append(f"{indent}{item},")
    lines.append("]")
    return "\n".join(lines)


def emit_prov_fun(name: str, items: list[str]) -> str:
    """Emit `p_<act> : Nat → Option String` from already-quoted Lean strings.

    A concatenated `Array` is rebuilt by the kernel when `decide` indexes it,
    and that rebuild does not fit in memory for a whole shard. A function of
    the index reduces only the branch for that index.
    """
    fun = "p_" + name[2:] if name.startswith("a_") else "p_" + name
    if not items:
        return f"def {fun} (_i : Nat) : Option String :=\n  none\n"
    chunk = 64
    parts: list[str] = []
    nodes: list[tuple[int, str]] = []
    for start in range(0, len(items), chunk):
        cname = f"{fun}_c{start // chunk}"
        nodes.append((start, cname))
        lines = [f"def {cname} (j : Nat) : Option String :=\n"]
        for offset, item in enumerate(items[start : start + chunk]):
            lines.append(f"  if j == {offset} then some {item} else\n")
        lines.append("  none\n")
        parts.append("".join(lines))

    def tree(group: list[tuple[int, str]]) -> str:
        if len(group) == 1:
            start, cname = group[0]
            if start == 0:
                return f"{cname} i"
            return f"{cname} (i - {start})"
        mid = len(group) // 2
        split = group[mid][0]
        return f"if i < {split} then {tree(group[:mid])} else {tree(group[mid:])}"

    parts.append(f"def {fun} (i : Nat) : Option String :=\n  {tree(nodes)}\n")
    return "\n".join(parts)


def key_module(act_key: str) -> str:
    return "K" + act_key.replace("-", "_")


def emit_array_def(name: str, ty: str, items: list[str]) -> str:
    """One def per 64-element literal, then a shallow tree of `++`.

    A single `#[]` or a long chain of `++` in one definition elaborates as
    one nested list and overflows `maxRecDepth`.
    """
    if not items:
        return f"def {name} : Array {ty} := #[]\n"
    chunk_names: list[str] = []
    parts: list[str] = []
    for index in range(0, len(items), 64):
        cname = f"{name}_c{index // 64}"
        chunk_names.append(cname)
        literal = array_literal(items[index : index + 64])
        parts.append(f"def {cname} : Array {ty} :=\n{literal}\n")
    groups = chunk_names
    level = 0
    while len(groups) > 8:
        new_groups: list[str] = []
        for start in range(0, len(groups), 8):
            gname = f"{name}_g{level}_{start // 8}"
            members = groups[start : start + 8]
            parts.append(f"def {gname} : Array {ty} :=\n  {' ++ '.join(members)}\n")
            new_groups.append(gname)
        groups = new_groups
        level += 1
    parts.append(f"def {name} : Array {ty} :=\n  {' ++ '.join(groups)}\n")
    return "\n".join(parts)


def ref_literal(item: dict) -> str:
    return (
        "{ site := "
        + lean_string(item["site"])
        + ", targetAct := "
        + lean_string(item["targetAct"])
        + ", target := "
        + lean_string(item["target"])
        + f", actPos := {item['actPos']}, provPos := {item['provPos']} }}"
    )


def write_lean(acts: list[Act], rows: list[dict]) -> None:
    keys_root = ROOT / "HuLaw" / "Keys"
    gen_root = ROOT / "HuLaw" / "Gen"
    if keys_root.exists():
        for path in keys_root.glob("*.lean"):
            path.unlink()
    if gen_root.exists():
        for path in gen_root.glob("*.lean"):
            path.unlink()
    keys_root.mkdir(parents=True, exist_ok=True)
    gen_root.mkdir(parents=True, exist_ok=True)

    by_year: dict[int, list[tuple[Act, dict]]] = {}
    for act, row in zip(acts, rows):
        by_year.setdefault(act.year, []).append((act, row))

    for _year, year_rows in sorted(by_year.items()):
        for act, _row in year_rows:
            keys = [lean_string(prov.key) for prov in act.provs]
            parts = [
                "import HuLaw.Basic\n\n",
                f"/-! Provision index for {act.key}. Generated. -/\n",
                "set_option maxHeartbeats 0\n\n",
                "namespace HuLaw.Keys\n\n",
                emit_prov_fun(lean_name(act.key), keys),
                "\nend HuLaw.Keys\n",
            ]
            (keys_root / f"{key_module(act.key)}.lean").write_text(
                "".join(parts), encoding="utf-8"
            )

    # Share the ordered Act identifiers without loading every provision module.
    index = [
        "import HuLaw.Basic\n\n",
        "/-! Act identifiers in the order used by Ref.actPos. Generated. -/\n",
        "namespace HuLaw.Index\n\n",
        emit_array_def("actKeys", "String", [lean_string(act.key) for act in acts]),
        "\nend HuLaw.Index\n",
    ]
    (ROOT / "HuLaw" / "Index.lean").write_text("".join(index), encoding="utf-8")

    known = {act.key for act in acts}
    shard_size = 40
    shard_names = []
    for shard_index in range(0, len(rows), shard_size):
        chunk = rows[shard_index : shard_index + shard_size]
        name = f"S{shard_index // shard_size:03d}"
        shard_names.append(name)
        cited: list[str] = []
        seen: set[str] = set()
        for row in chunk:
            for item in row["refs"]:
                target = item["targetAct"]
                if target in known and target not in seen:
                    seen.add(target)
                    cited.append(target)
        # A host with only external targets still needs its own source keys.
        for row in chunk:
            host = row["act"].key
            if host not in seen:
                seen.add(host)
                cited.append(host)
        body = ["import HuLaw.Index\nimport HuLaw.Faults\nimport HuLaw.Sites\n"]
        for target in cited:
            body.append(f"import HuLaw.Keys.{key_module(target)}\n")
        body.append("\nset_option maxRecDepth 8192\nset_option maxHeartbeats 0\n\n")
        body.append("namespace HuLaw.Gen\n\n")
        # One lookup per Act. A shared lookup closes every theorem over
        # every imported Act, and `decide` then unfolds Acts the theorem
        # does not cite.
        for row in chunk:
            act = row["act"]
            ident = lean_name(act.key)
            targets: list[str] = []
            seen_targets: set[str] = set()
            for item in row["refs"]:
                target = item["targetAct"]
                if target in known and target not in seen_targets:
                    seen_targets.add(target)
                    targets.append(target)
            body.append(
                f"def lookup_{ident} (act : String) : Nat → Option String :=\n  match act with\n"
            )
            for target in targets:
                fun = "p_" + target.replace("-", "_")
                body.append(f"  | {lean_string(target)} => HuLaw.Keys.{fun}\n")
            body.append("  | _ => fun _ => none\n\n")
            body.append(emit_array_def(f"refs_{ident}", "Ref", [ref_literal(item) for item in row["refs"]]))
            body.append("\n")
            body.append(emit_array_def(f"faults_{ident}", "Ref", [ref_literal(item) for item in row["faults"]]))
            body.append(
                f"theorem {ident}_refs :\n"
                f"    unresolvedAt lookup_{ident} refs_{ident} = faults_{ident} := by\n"
                f"  native_decide\n\n"
            )
        # Check the position of every cited Act, including unresolved rows.
        arrays = [f"refs_{lean_name(row['act'].key)}" for row in chunk]
        body.append(
            f"theorem {name}_actPositions :\n"
            f"    {array_literal(arrays, indent='      ')}.all\n"
            "      (fun rs => rs.all (actPositionOk HuLaw.Index.actKeys)) = true := by\n"
            "  native_decide\n\n"
        )
        # Distinguish a missing name from a stale position in the fault list.
        checks = []
        for row in chunk:
            ident = lean_name(row["act"].key)
            checks.append(
                f"faults_{ident}.all (faultOkAt HuLaw.Index.actKeys.size lookup_{ident})"
            )
        body.append(
            f"theorem {name}_faultReasons :\n"
            f"    {array_literal(checks, indent='      ')}.all id = true := by\n"
            "  native_decide\n\n"
        )
        # Walk the source keys once per host, including those with no citations.
        checks = []
        for row in chunk:
            act = row["act"]
            fun = "p_" + act.key.replace("-", "_")
            checks.append(f"sitesOk HuLaw.Keys.{fun} {len(act.provs)} refs_{lean_name(act.key)}")
        body.append(
            f"theorem {name}_sourceSites :\n"
            f"    {array_literal(checks, indent='      ')}.all id = true := by\n"
            "  native_decide\n\n"
        )
        body.append("end HuLaw.Gen\n")
        (gen_root / f"{name}.lean").write_text("".join(body), encoding="utf-8")

    # Importing every shard in one file loads the whole statute book.
    all_text = (
        "/-!\n"
        "The cross-reference proofs are `HuLaw/Gen/S*.lean`.\n"
        "`tools/build-sequential.sh` builds them one at a time.\n"
        "-/\n"
    )
    (gen_root / "All.lean").write_text(all_text, encoding="utf-8")

    # The root module does not import every shard. Importing them together
    # makes one Lean process load the whole statute book. `tools/build-sequential.sh`
    # builds each shard on its own, which is what checks the references.
    (ROOT / "HuLaw.lean").write_text(
        "import HuLaw.Basic\nimport HuLaw.Smoke\n",
        encoding="utf-8",
    )
    print(f"wrote {len(acts)} key modules and {len(shard_names)} shards")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=["golden", "emit"])
    parser.add_argument("--only", default="", help="Comma-separated act keys, or empty for all")
    args = parser.parse_args()
    if args.command == "golden":
        golden()
        return
    only = {item for item in args.only.split(",") if item} or None
    emit(only)


if __name__ == "__main__":
    main()
