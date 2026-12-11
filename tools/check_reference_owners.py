#!/usr/bin/env python3
"""Verify the Avt. and government-decree point lists in the pinned snapshot."""
from collections import Counter
import subprocess

from generate import SNAPSHOT_DIR, SNAPSHOT_SHA
from tools.hu_law import classify_ref, load_corpus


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


if __name__ == "__main__":
    main()
