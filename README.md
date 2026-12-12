# Hungarian statutes, as structure, in Lean

A Lean 4 library of the **structure** of Hungarian Acts: every provision gets a definition, and every cross-reference the parser keeps is checked against the provision it names.

The check answers one question. Does this citation name a provision that is in the snapshot? It does not answer what the provision requires, who it binds, or what it means.

**Level claimed: Structure only.** Sections, numbering, and cross-references. A duty stored as text, with a label, would still be structure. This repository does not store that text.

The public source is <https://github.com/szilagyipal/lean-hungarian-law>.

## Reproduce the structural review

This branch combines five changes proposed upstream. [Numbered points](https://github.com/szilagyipal/lean-hungarian-law/pull/2) · [Chapter headings](https://github.com/szilagyipal/lean-hungarian-law/pull/3) · [Government decrees](https://github.com/szilagyipal/lean-hungarian-law/pull/4) · [Avt.](https://github.com/szilagyipal/lean-hungarian-law/pull/5) · [Act positions in Lean](https://github.com/szilagyipal/lean-hungarian-law/pull/6)

It also tests how the parser handles disjoint ranges, nested decimal definitions, omitted parent letters and short names defined in a particular Act. The [corrections log](CORRECTIONS.md) describes the scope and the remaining uncertainties. The Lean checks apply to the emitted catalog and references. Accuracy against the source requires an independent reading.

Run the following checks after providing the pinned input described in [REPRODUCE.md](REPRODUCE.md).

```sh
python3 tools/generate.py golden
python3 tools/test_check_keys.py
python3 tools/check_faults.py
python3 tools/check_reference_owners.py
python3 tools/generate.py emit
python3 tools/check_keys.py
git diff --exit-code -- HuLaw HuLaw.lean results data
sh tools/build-sequential.sh
```

The snapshot test checks all 28 point references in § 76 of Act `2017-CL` and 14 control references in § 74/A against the indexed targets in Act `2017-CLIII`. It also checks all 19 selected points in three provisions that cite Government Decree 179/2023. Those references fall outside the Acts-only index. Further tests cover the eight historical Avt. letters, locally defined names, vacant points and two lists with deliberate gaps.

The same test distinguishes four locally declared uses of Vtv., the explicit Kttv. list in Act `2011-LXVI` and the neighbouring list that names Mt. It also checks the scope of subsequent paragraphs and the heading label `24/B`. The two synthetic test scripts need no snapshot. They exercise rejected output fields and malformed reference arrays, respectively.

## Röviden, magyarul

Ez a tároló a magyar törvények **szerkezetét** írja le Lean 4-ben: minden rendelkezésnek van azonosítója, és a felismert hivatkozásokról Lean ellenőrzi, hogy a megnevezett rendelkezés szerepel-e a pillanatképben. A szöveg nincs a tárolóban. A nyilvános tároló: <https://github.com/szilagyipal/lean-hungarian-law>. Nem állítjuk, hogy egy rendelkezés mit jelent, kire vonatkozik, vagy hogy hatályos-e egy későbbi napon. A számok a lexifina/hungary-law `b98b5f0` commitjából készültek, amely a Nemzeti Jogszabálytár egységes szerkezetű szövegére hivatkozik. A NJT felhasználási feltételei a szöveg tömeges letöltését és adatbázis építését nem engedik, ezért innen a szöveget nem másoltuk.

## What was copied

The pipeline follows [Encoding a body of law](https://github.com/legalese/legal-formalization-resources/blob/main/CONTRIBUTING.md#encoding-a-body-of-law), step 1 (get the text) and step 2 (encode the structure in Lean).

Two public pipelines were the models:

- **[lean-canadian-law](https://github.com/richardsondx/lean-canadian-law)** is the one this repository adapts. It is built for a whole statute book: parse a consolidated source, emit one Lean value per instrument, and prove with `decide` that each cross-reference's index lands on the provision it names. `REPRODUCE.md` and `CORRECTIONS.md` there are the pattern for the same files here. The Canadian experience is the reason the unresolved list is not headlined as a list of defects: most of what a first parser called dead later pointed somewhere real.
- **[hukum-id-lean](https://github.com/thoriqakbar0/hukum-id-lean)** is the model for the claim. It says, level by level, what it does not claim. This README does the same.
- **[lean-us-law](https://github.com/lexifina/lean-us-law)** `Logic/README.md` ("Using the theory for another body of law") is the next kind of work: rules, outcomes, contradictions, gaps. That is meaning. It is not what these files do. Step 3 of the guide, an L4 encoding of one Act, is named below as a next step and is not started.

## What is in the snapshot

2,048 instruments: the Fundamental Law and every Act directory in the snapshot (`torvenyek/` plus `alaptorveny/`). Decrees, resolutions, the gazette and court decisions are not included.

| | Count |
|---|---:|
| Acts, including the Fundamental Law | 2,048 |
| Provisions (sections, articles, paragraphs, points, chapters, annexes as one node) | 434,334 |
| References the parser kept | 248,817 |
| Resolved to a provision | 219,006 |
| of which the provision is vacant or only a repeal placeholder | 11,823 |
| Named provision is not in that Act | 20,128 |
| Named Act is not in the snapshot | 7,430 |
| References in section groups of a government decree (outside the Act snapshot) | 336 |
| Structural label that matches more than one provision (set aside) | 36 |
| Citations inside a quoted treaty text (set aside) | 1,881 |

Lean checks the 246,564 references that are in scope (resolved, vacant, missing provision, missing Act). Each Act's theorem states the unresolved ones exactly. The build fails if that list disagrees with the index. The summary also counts 336 references to government decrees, 36 ambiguous labels and 1,881 citations in quoted treaty text.

Each shard also checks every stored Act position against the ordered Act identifiers in `HuLaw/Index.lean`. A reference to an absent Act must use the catalog size as its position and name an Act outside the catalog. This check covers references to missing provisions too. It tests agreement with the generated catalog. The choice of Acts and their order still come from the generator.

Each unresolved row has a further check. For an absent Act the provision position must be zero and the lookup must have no first key. For a known Act the position must be the first gap after a nonempty sequence of keys, and none of those keys may equal the target. This catches a real provision incorrectly listed as missing even if the same wrong position appears in both generated arrays.

`HuLaw.checkedFault_iff` proves what the combined checks mean for any lookup that reads the cited Act's finite key array. The proof assumes this correspondence. The generated checks run on the emitted lookup functions. They do not independently establish that those functions cover the source edition.

The source side is checked as well. Each shard visits the keys of each citing Act in order. A reference can be consumed only when its site matches the current key. Repeated sites are allowed and provisions without references can be skipped. The core Lean theorem `HuLaw.sourceSite_exists` proves that every accepted row has a source key in the supplied lookup. This does not establish that the text at that site contains the citation or that every citation was extracted.

The generated theorems use `native_decide`: Lean's compiler runs the comparison, and the kernel accepts the result. Kernel `decide`, which reduces the comparison inside the proof, is what `HuLaw/Smoke.lean` uses. On a long citation list the kernel reduction does not fit in one process, so the statute-book theorems use the compiler.

The shape that is modelled, where the snapshot marks it:

- Könyv, Rész, Cím, Fejezet, alcím, each as its number or label plus at most a short title (80 characters)
- § (szakasz), including `6:519` and `28/B`
- (bekezdés), including `(4a)`
- pont `a)`, numbered pont `20. pont`, alpont `aa)`
- cikk of the Fundamental Law, kept apart as `I)` and `I.` and `1.`
- a citation of another Act by year and number (`2013. évi V. törvény`) or by a short name the text defines (`a továbbiakban: Ptk.`)

## What this does not claim

| | Claimed here | Not claimed |
|---|---|---|
| **Source** | Identifiers and the edition row Lexifina recorded for each Act in commit `b98b5f0` (10 October 2026). Two NJT pages were read to check samples. | That the files are the authentic Magyar Közlöny text, or NJT's text on a later day. 64 Act README rows are dated after 10 October 2026; the bytes are still that commit. |
| **Structure** | The provisions and references in the tables above, as Lean checks them. | Annex rows (also of an annex printed after the last § of a section file), every restarted chapter number, a `(1)` inside a file the snapshot left empty, paragraphs of a Fundamental Law closing point. See `CORRECTIONS.md`. |
| **Decisions and arithmetic** | Nothing. | Any amount, deadline, threshold or yes/no answer. |
| **Obligations over time** | Nothing. | Parties, duties, breach, or what a person must do. |
| **Force** | A vacant flag when the snapshot body is empty or is only a bracketed note. | That a provision is in force on a date after the edition row, or that a repeal note the snapshot dropped is still there. |

`lake build` proves that the theorems follow from these definitions. It does not prove that the definitions match a reading of the Act, and it is not legal advice.

## Source and terms

Official consolidated text: [Nemzeti Jogszabálytár](https://njt.jog.gov.hu). Terms read on 10 December 2026: [felhasználási feltételek](https://jog.gov.hu/felhasznalasi-feltetelek).

Szjt. 1. § (4), as the terms quote it, leaves the statute itself outside copyright. The same terms protect NJT as a database, and they forbid bulk download, bots, and any database or collected edition built from text taken off the service. Quotation with a link to the NJT home page is allowed. This repository stores identifiers, hierarchy and citation targets. It does not store the wording.

The generator's input is the Lexifina snapshot named in `REPRODUCE.md`, kept in a gitignored cache. Lexifina's arrangement is CC0; Lexifina states the same Szjt. 1. § (4) point for the words, and says the text is a consolidation, not the authentic edition.

The code in this repository (the parser, the Lean checker, the docs) is under the MIT license in `LICENSE`.

## Layout

| Path | Role |
|---|---|
| `HuLaw/Basic.lean` | `Ref`, and the check that an index lands on the named provision |
| `HuLaw/Faults.lean` | Executable checks for missing Acts and missing provision keys |
| `HuLaw/FaultSpec.lean` | Characterization of the combined checks for a finite key array |
| `HuLaw/Sites.lean` | Ordered source-site check and proof of source key membership |
| `HuLaw/Smoke.lean` | Handwritten checks of hits, misses and stale Act positions |
| `HuLaw/Index.lean` | The ordered Act identifiers, without importing the provision modules |
| `HuLaw/Keys/` | One file per Act: the provision key at each index |
| `HuLaw/Gen/` | Citations and `native_decide` proofs for each batch of Acts |
| `tools/hu_law.py`, `tools/generate.py` | Parser and emitter |
| `results/summary.json` | The counts above |
| `results/editions.jsonl` | One edition row per Act |
| `results/unresolved.jsonl` | Every in-scope reference that does not resolve |
| `CORRECTIONS.md` | Misreadings that were fixed, and samples that were read |

## Hand-checked samples

`CORRECTIONS.md` records what was read. The short version: the citations that looked, on the pilot Acts, like holes in the current text were either a repealed Act that the snapshot does not contain (1987. évi XI. törvény, cited from Jat. 34. §; 1949. évi XX. törvény, cited from the Fundamental Law's closing provisions; 1952. évi III. törvény, cited from Pp. 630) or a same-Act citation the first parser had given to the wrong Act (Btk. 83. § (1) cites Btk. 82. § (2), which is there).

No defect in the live wording is reported from this pass. The unresolved file is the list a later reader can sample. In the pinned Tpvt. edition, 43/G. § (2) b) cites point 10 of 63. § (8). That reference now resolves to `63/(8)/n:10`. At § 34/A(a), the two chapters belong to the former Criminal Code, which is absent from the snapshot. All nine chapters cited in § 34/A(b) resolve in the current Criminal Code.

The person to read them first is Pál Szilágyi, who this library is for. The Ministry of Justice is the body that can amend an Act, and it should be told only after a person has confirmed that a miss survives the statute as published and that someone would be treated differently because of it. This pass does not make that report.

## Next step

Step 3 of the guide is meaning, in L4, of one Act or one part of one. The natural first piece is part of the Tpvt.: Chapter IV (restrictive agreements, 11. § and the following sections) or the merger thresholds in 24. §, written from the seat of the undertaking the Act addresses, with both readings recorded where the words allow two. That work is not in this repository.

## Build

Lean 4.23.0, no Mathlib. The first build of every shard should be sequential:

```sh
sh tools/build-sequential.sh
```

Details, the snapshot commit, and the edition rule are in `REPRODUCE.md`.
