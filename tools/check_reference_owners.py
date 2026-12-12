#!/usr/bin/env python3
"""Verify citation ownership and list structure on the pinned snapshot."""
from collections import Counter
import re
import subprocess

from generate import SNAPSHOT_DIR, SNAPSHOT_SHA
from tools.hu_law import classify_ref, load_corpus, structural_hits


def require(condition, label):
    if not condition:
        raise SystemExit(f"FAIL {label}")


def main():
    head = subprocess.check_output(["git", "-C", SNAPSHOT_DIR, "rev-parse", "HEAD"], text=True).strip()
    require(head == SNAPSHOT_SHA, "unexpected snapshot revision")
    changes = subprocess.check_output(
        ["git", "-C", SNAPSHOT_DIR, "status", "--porcelain", "--", "alaptorveny", "torvenyek"], text=True
    )
    require(not changes.strip(), "snapshot input differs from its pinned commit")
    corpus, _ = load_corpus(SNAPSHOT_DIR)
    acts = {a.key: a for a in corpus}

    avt_owner = "2017-CLIII"
    expected = Counter((avt_owner, f"29/(1)/n:{n}", "hit") for n in (6, *range(9, 22)))
    for site in ("74/A/(1)", "76/(2)", "76/(2a)"):
        observed = Counter()
        for ref in acts["2017-CL"].refs:
            if ref.site == site and ref.target.split("/", 1)[0] == "29":
                status, key = classify_ref(ref, acts, {})
                observed[ref.target_act, key, status] += 1
        require(observed == expected, f"2017-CL {site}: {observed}")
        print(f"2017-CL {site}: all 14 points resolve in {avt_owner} §29(1)")

    lists = {
        ("2017-CL", "83/(1)/a"): (4, 5, 6, 7, 9, 17, 19),
        ("2017-CL", "83/(3)/a"): (1, 2, 4, 5, 6, 7),
        ("2026-LXXIV", "15/a"): (1, 2, 4, 5, 6, 7),
    }
    for (host, site), numbers in lists.items():
        refs = [r for r in acts[host].refs if r.site == site]
        rows = Counter(classify_ref(r, acts, {}) for r in refs)
        require(all(status == "outside" for status, _ in rows), f"{host} {site}: Act lookup in decree list")
        for n in numbers:
            require(rows["outside", f"25/(2)/n:{n}"] == 1, f"{host} {site}: decree §25(2) point {n}")
        print(f"{host} {site}: {len(numbers)} expected points of decree §25(2), all external")

    def destinations(host, site, section=None):
        rows = Counter()
        for ref in acts[host].refs:
            if ref.site != site:
                continue
            if section is not None:
                anchor = re.match(r"(?:\d+:)?\d+(?:/[A-Z])?(?=/|$)", ref.target)
                if not anchor or anchor[0] != section:
                    continue
            status, key = classify_ref(ref, acts, {})
            rows[ref.target_act, key, status] += 1
        return rows

    historical = Counter((avt_owner, f"29/(1)/{letter}", "miss_prov") for letter in "ijklmnop")
    require(destinations("2018-LXXXII", "169/(1)", "29") == historical, "historical Avt. letters")
    require(destinations("1993-XLVIII", "28/(4a)", "27") == Counter({("2009-LXXVI", "27/(3)", "hit"): 1}),
            "locally defined Szolg. tv. overrides a coincidental same-Act match")
    print("Act names: eight historical misses retained and a coincidental local hit corrected")

    points = Counter(("1991-XXXIV", f"37/n:{n}", "hit") for n in (3, 18, 20, 21, 22, 27, 28, 29))
    require(destinations("1991-XXXIV", "41", "37") == points, "numbered list after decimal headings")
    shapes = {p.key: p for p in acts["1991-XXXIV"].provs}
    require(all(f"37/n:{n}" in shapes for n in range(1, 33)), "section 37 integer coverage")
    require(all(shapes[f"37/n:{n}"].vacant for n in (23, 31)), "section 37 empty points")
    require(destinations("1990-C", "52/n:71") == Counter({("2005-CLXXXIII", "2/n:5.2/d", "hit"): 1}),
            "decimal parent and letter")
    print("Decimal lists: eight restored citations, two empty points and a nested letter")

    expected = Counter(
        ("2010-CLXXXV", "56/" + label, "hit_vacant" if label == "b" else "hit")
        for label in "b c d/dc d/df d/dg d/dh d/di d/dj d/dk d/dl d/dm f g h i".split()
    )
    require(destinations("2010-CLXXXV", "57/(3)", "56") == expected, "siblings in mixed point list")
    # The same sentence also names five points of a different paragraph in § 57.
    own = Counter(("2010-CLXXXV", f"57/(2)/{label}", "hit") for label in "abcde")
    require(destinations("2010-CLXXXV", "57/(3)", "57") == own, "preserve only the five explicit § 57 points")
    for site in ("15/(1)/e", "15/(2)/b"):
        letters = Counter(("2012-II", "83/(1)/" + letter, "hit") for letter in "bcdehi")
        require(destinations("2005-CXXXV", site, "83") == letters, f"disjoint ranges at {site}")
    print("Letter lists: 15 mixed targets and two disjoint lists with no extra f) or g)")

    # Two distinct codes are named in the same provision, each followed by a list.
    long_groups = destinations("2017-CLII", "23/(4)")
    for owner, target, status in (
        ("1978-IV", "258/C/(2)", "miss_act"),
        ("2012-C", "186/(1)", "hit"),
        ("2012-C", "249/(1)", "miss_prov"),
        ("2012-C", "379/(6)", "miss_prov"),
    ):
        require(long_groups[owner, target, status] == 1, f"qualified list at {owner} {target}")
        require(not any(a == "2017-CLII" and key == target for a, key, _ in long_groups),
                f"duplicate host citation at {target}")
    print("Long lists: distinct owners preserved across the two named Acts")

    # Vtv. has multiple expansions across the corpus. Nvtv. is a distinct
    # abbreviation in the very same sentence as the first Vtv. below.
    for host, site, section, owner, key, status, count in (
        ("2017-LXXIV", "2", "13", "2011-CXCVI", "13/(3)", "hit", 1),
        ("2017-LXXIV", "2", "36", "2007-CVI", "36/(1)", "hit", 1),
        ("1994-XLII", "24/A/(3)", "30", "2017-CLII", "30/(4)", "hit", 2),
        ("2012-XLI", "17/(2)", "77", "2005-CLXXXIII", "77/(2)", "hit", 1),
    ):
        require(destinations(host, site, section) == Counter({(owner, key, status): count}),
                f"local owner at {host} {site} section {section}")
    absent = Counter({("2003-CXXVI", "16", "miss_act"): 3, ("2003-CXXVI", "16/(12)", "miss_act"): 1})
    require(destinations("2007-CLXXXI", "19/(5)", "16") == absent, "Vtv. outside the corpus")
    print("Vtv.: four locally declared Acts, including an absent one, with a separate Nvtv. control")

    pair = Counter(("1988-I", f"20/(11)/{child}", "hit") for child in ("a/ab", "b/bc"))
    require(destinations("1988-I", "20/A", "20") == pair, "coordinated subpoints under section 20")
    require(not destinations("1988-I", "20/A", "20/A"), "no stray point under section 20/A")
    continued = destinations("2000-C", "152/B/(3)", "151")
    for path in ("(6)/b", "(6)/i", "(7)/f", "(8)/h", "(9)", "(10)", "(11)", "(13)"):
        require(continued["2000-C", f"151/{path}", "hit"] == 1, f"continued paragraph {path}")
    nested = destinations("1996-LXXXI", "24/A/(20a)")
    for path in ("b/bd", "b/bg", "c/cb", "c/cf", "d/dc", "d/dg"):
        require(nested["1996-LXXXI", f"22/C/(1)/{path}", "hit"] == 1, f"joined subgroup {path}")
    print("Explicit subpoints: letter parents and subsequent groups stay under the cited section")

    # Check every explicit occurrence, including 23 that previously happened
    # to resolve in the host. A neighbouring list names a different code.
    selections = ("2011-LXVI", "21/A/(1)/a")
    explicit = Counter()
    other = Counter()
    for ref in acts[selections[0]].refs:
        if ref.site == selections[1]:
            (explicit if "§" in ref.raw else other)[ref.target_act] += 1
    require(explicit == Counter({"2011-CXCIX": 202}), "Kttv. selection")
    require(other == Counter({"2011-LXVI": 22}), "unqualified references in the selection point")
    require(all(status in {"hit", "hit_vacant"} for owner, key, status in destinations(*selections)
                if owner == "2011-CXCIX"), "Kttv. selection keys")
    neighbours = destinations("2011-LXVI", "21/A/(1)/b")
    require(sum(neighbours.values()) == 6 and all(owner == "2012-I" for owner, _, _ in neighbours),
            "Mt. selection in point b")
    print("Selection lists: 202 explicit Kttv. targets, 22 unqualified references and six Mt. targets")

    repeated = destinations("2012-XXXVI", "124/B/(8)")
    totals = Counter()
    for (owner, key, status), count in repeated.items():
        totals[owner] += count
    require(totals == Counter({"2011-CXCIX": 42, "2012-XXXVI": 2}), "abbreviated list scope")
    require(destinations("1995-LXXIII", "29/(2)", "32")["1992-LXXXIV", "32/(1)", "miss_prov"] == 1,
            "historical provision absent under the qualified Act")
    heading = destinations("2011-CXII", "52/(1b)")
    require(sum(n for (owner, key, status), n in heading.items()
                if owner == "2011-CXII" and "/alcim:24/B " in key and status == "hit") == 1,
            "slash in a heading number")
    print("Abbreviated lists and heading labels: historical miss retained, heading 24/B resolved")

    # Both Acts contain § 40(4). The explicit host qualifier, not the
    # existence of the number, determines which Act owns it.
    require(any(p.key == "40/(4)" for p in acts["2012-XXXVI"].provs),
            "competing key in the Act named inside the amending title")
    require(destinations("1996-LVII", "95/K/(1)", "40") ==
            Counter({("1996-LVII", "40/(4)", "hit"): 1}), "Tpvt. after an amending title")
    tax = "1995-CXVII"
    historical = Counter((tax, key, "miss_prov") for key in
                         ("70/(1a)/a/ab", "70/(1a)/b/bb", "70/(3)/a/ad"))
    require(destinations(tax, "89/(1)", "70") == historical, "historical tax subpoints")
    require(destinations(tax, "89/(1)", "71") == Counter({(tax, "71/(2)/a", "hit"): 1}),
            "next numbered tax section")
    continued = Counter((tax, f"67/A/({n})", "hit") for n in ("1", "3a", "3d", "4", "5", "5a", "6", "7"))
    require(destinations(tax, "89/(2)", "67/A") == continued, "tax list after optional comma")
    require(destinations(tax, "89/(2)", "62") == Counter({(tax, "62/(2)", "hit"): 1}),
            "overlapping section number after optional comma")
    require(destinations(tax, "89/(3)", "68") == Counter({(tax, "68/(1)", "hit"): 1}),
            "neighbouring provision after amending title")
    print("Amending titles: Tpvt. and tax references stay with their explicitly named hosts")

    tpvt = "1996-LVII"
    relative = Counter((tpvt, f"76/A/{letter}", "hit") for letter in "abc")
    require(destinations(tpvt, "76/A/d", "76/A") == relative, "references within section 76/A")
    require(not destinations(tpvt, "76/A/d", "76"), "no references to the unsuffixed section")
    print("Suffixed source: three relative points in Tpvt. section 76/A")

    for site, section, paragraph, points in (
        ("13/(2b)", "13", "2", "ab"),
        ("63/(8)/n:16", "62", "1", "ab"),
        ("63/A/(1)", "62", "1", "ab"),
        ("67/(8)", "67", "7", "ab"),
        ("67/(8)", "76", "1", "bc"),
    ):
        expected = Counter((tpvt, f"{section}/({paragraph})/{point}", "hit") for point in points)
        require(destinations(tpvt, site, section) == expected, f"joined Tpvt. points at {site}")
    for host, site, target in (("1992-XLIV", "24/P/(1)/a", "24/P/(1)/b"),
                               ("2019-LXXX", "27/(1)/d", "27/(1)/d")):
        require(destinations(host, site)[host, target, "hit"] == 1, f"point after a word at {site}")
    print("Letter lists: five joined groups under Tpvt. and two word-boundary controls")

    host = "1996-XXXVIII"
    options = structural_hits(acts[host].provs, "cim:3")
    require(len(options) == 4 and options.count("cim:3") == 1, "four title candidates")
    require(destinations(host, "60/A/(3)")[host, "cim:3", "ambiguous"] == 1,
            "a bare key does not resolve a repeated title")
    print("Title 3: one bare and three titled keys, one ambiguous reference")


if __name__ == "__main__":
    main()
