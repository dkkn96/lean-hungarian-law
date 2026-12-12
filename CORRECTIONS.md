# Corrections log

10 December 2026. Snapshot `b98b5f0ff1ffe560ff4118562596db1bd5062677` of lexifina/hungary-law. Generator in this commit.

The guide this project follows says that a reference which looks dead is often one the script misread. Hungarian citation grammar is full of suffixes (`-a`, `-ában`, `-ára`), ranges (`a)–c) pontja`, `3–6. §`), `és`, and an Act named in a chapeau whose sections are listed in the points below. This log is the record of those misreadings that were found by reading samples, and of what was changed before a miss was left in `results/unresolved.jsonl`.

## Fixed before the published counts

1. **A point range ate the word `és`.** `c) és d) pontja` was read as the letters `c`, `s` and `d`, because every Latin letter was collected, not only a letter that stands before `)`. Fixed by requiring the parenthesis. Checked on `2. § (5) bekezdés c) és d) pontja` → `2/(5)/c` and `2/(5)/d`.

2. **`17/A–20. §` collapsed to `20. §`.** A range with a letter suffix is not a run of integers. The generator now keeps both ends and every section of that Act that sorts between them.

3. **`(2) bekezdés, (3) bekezdés a) pont, (4)–(4a) bekezdés` lost everything after the first paragraph.** The comma was not treated as a continuation, and a word-boundary check rejected the comma. Fixed. Checked on the Criminal Code's citation of its own 197. § inside 26. § (3) c).

4. **`I. Fejezet` followed by the chapter's name was dropped.** An all-caps or mixed-case title under a Fejezet was stored as a new division and cleared the chapter. A title in the same heading batch is now only a name. The Criminal Code's chapter count went from 5 to its full sequence (I through the high forties).

5. **An Act named in the chapeau was invisible to the points.** Jat. 34. § (2) says the 1987. évi XI. törvény, and point a) cites `46. § (1)`. The point's own text does not repeat the year. The first pass charged 46. § (1) to the 2010 Act. The generator now keeps an Act named in the parent provision when the point itself names none. After the fix, that citation is `1987-XI` / `46/(1)`.

6. **The nearest Act name was applied too far.** Btk. 83. § (1) mentions the 2017. évi XC. törvény for that Act's Chapter XCIX, and then says `a 82. § (2) bekezdése`. Section 82 (2) is the Criminal Code's own mitigation scale; the section exists in the snapshot (`82. § (1)` and `(2)` with points a)–d)). The 2017 Act's own 82. §, read on NJT on 10 December 2026 (`jogszabaly/2017-90-00-00`), has points a)–c) and no (2). Attaching 82 to the Be. would have published a false fault. An Act name is no longer reused for a later section when `Fejezet`, `Rész`, `Könyv`, `Cím`, `cikk` or `melléklet` stands between them.

7. **Historical Acts are written as `1. cikk`, and later text cites them as `68. §`.** Where the snapshot's own heading is `cikk:N`, a citation `N. §` now resolves to that heading. A `Rész` stored as `I` also matches a citation `1. Rész`, and the reverse.

8. **Annex files were not provisions.** `melleklet-1.md` is now one provision `melleklet:1` (roman files likewise). The inside of an annex is not split into points. A citation of the annex as a whole can resolve. A citation of a row inside it often cannot. Those misses stay in the unresolved file and are a limit of the model, recorded below.

9. **A sentence became a Könyv or a Rész.** The heading test looked for the letters of `könyv` or `rész` anywhere, so `törvénykönyv` and `üzletrész` matched, and a treaty sentence with no number was stored as the key. A heading is now a label only when the line starts as a Könyv, Rész, Cím, Fejezet or alcím. The key is that number, plus a title of at most 80 characters when the next line is a short name. A sentence, a point that starts `(b)` or `(ii)`, and the body of a section that prints a treaty (`egyezmény szövege`, `hivatalos fordítás`, `hiteles … nyelvű szövege`) are set aside. Annex files are not read as headings. A Könyv printed after the last § of a file is kept, so the next file is not left under the previous book. `tools/check_keys.py` fails if a generated key or a results field is over its cap or reads as a sentence. Official Act titles in `results/editions.jsonl` stay, cut at 200 characters.

10. **The committed files were behind the generator.** `python3 tools/generate.py emit` on `b98b5f0`, run with the generator of the first commit, did not give the committed files. 24 files in `HuLaw/Keys` differed: some long alcím and Fejezet titles, cut at 80 characters, that the committed files did not have. The run had 24 more provisions, and 6 more citations resolved. Every generated file is now written by the generator in this commit.

11. **A numbered row of a list became an alcím.** A line such as `12. fogalom: …`, `3. a …`, `2. Név:`, `1997. évi … törvény módosítása`, or a numbered paragraph of a treaty that ends in a full stop or carries `hogy`, was read as an alcím heading. The last such row before the next § became a key, with up to 80 characters of a definition or of a treaty sentence as its title. A numbered line is now an alcím only when its text starts with a capital letter, has no definition colon, does not end in a colon or a full stop, and does not carry `hogy`. A single lowercase word (`1. alfejezet`, `7. szakasz`) stays a label. `tools/check_keys.py` fails on an alcím title that reads as a list row. 45 provisions went, and no citation changed status. One real alcím went with them: 2011. évi CCIV. törvény 28. alcím, whose heading in the snapshot ends in a full stop.

12. **An annex printed after the last § of a file was read as headings.** 64 section files print `## Melléklet …` and the annex below it, in the file of the last section. Each row of that annex was a heading candidate, so definition rows, table cells and the Parts and Chapters of an annexed agreement became keys. The lines after such a heading are now set aside until the next § or cikk line, as the inside of a `melleklet-N.md` file is. 32 provisions went. 7 citations that had landed on a heading inside such an annex now miss: 5 in the 2003. évi CX. törvény (`a melléklet II. része`), 1 in the 2005. évi CVII. törvény and 1 in the 2010. évi XLI. törvény.

## Chapter citations checked on 11 December 2026

The introductory text of Tpvt. § 34/A cites § 24 of Act `2019-CVII`. Point (a) names the former Criminal Code, `1978-IV`, and refers to its chapters XVII and XVIII. The earlier parser switched back to the introductory Act for chapter XVIII. The same change of target occurred at § 6/B(3)(a) of `1996-CXVI`. Both references to chapter XVIII now identify `1978-IV`. They remain unresolved because this snapshot omits the former code. [Tpvt. § 34/A](https://github.com/lexifina/hungary-law/blob/b98b5f0ff1ffe560ff4118562596db1bd5062677/torvenyek/1996/1996-evi-lvii-torveny/34-a-paragrafus.md) · [Act 1996-CXVI, § 6/B](https://github.com/lexifina/hungary-law/blob/b98b5f0ff1ffe560ff4118562596db1bd5062677/torvenyek/1996/1996-evi-cxvi-torveny/6-b-paragrafus.md)

Point (b) of Tpvt. § 34/A names the current Criminal Code, `2012-C`. Its chapter range XXXV–XLIII follows a list. All nine chapter labels have unique keys in that code. The reference from the introductory text continues to resolve to `2019-CVII`, § 24.

The corpus comparison identified three further occurrences of the same construction. At § 34(4)(b)(bb) of `2000-XLII` and § 18/D(2)(b)(ba) of `2004-XXIV`, chapters X and XI both belong to `1978-IV`. The previous target for chapter XI of the first citation was a real chapter of the host Act. At § 10(4)(b)(bb) of `2007-CXVII`, chapters XXVII and XXXV belong to `2012-C`. The reference to chapter XXXV now resolves there.

## Numbered points checked on 11 December 2026

The pinned Tpvt. edition has a point 10 in § 63(8). The earlier index placed it at `63/n:10`, so the reference from § 43/G(2)(b) missed it. The same source provision also cites points 1, 9, 10 and 17 together. The parser now emits all four targets and the separate occurrence of point 10 under `63/(8)`. The same-Act references in § 95/N(1) and (2) resolve to points 17 and 18. [Pinned § 43/G](https://github.com/lexifina/hungary-law/blob/b98b5f0ff1ffe560ff4118562596db1bd5062677/torvenyek/1996/1996-evi-lvii-torveny/43-g-paragrafus.md) · [Pinned § 63](https://github.com/lexifina/hungary-law/blob/b98b5f0ff1ffe560ff4118562596db1bd5062677/torvenyek/1996/1996-evi-lvii-torveny/63-paragrafus.md)

A citation can omit the paragraph. In Act `2013-XXXVI`, § 354(1) and (2) both cite point 10 of § 3. There is one such point under § 3(1). The resolver uses an exact section-level key first, then accepts a unique match under a paragraph of the same section. If several paragraphs have the cited point number, the reference is set aside as ambiguous. [Pinned § 354](https://github.com/lexifina/hungary-law/blob/b98b5f0ff1ffe560ff4118562596db1bd5062677/torvenyek/2013/2013-evi-xxxvi-torveny-ve/354-paragrafus.md)

Mixed lists can contain a range followed by another point or range. In Act `2023-LII`, § 156(3), the parser resolves all 24 points cited under § 155(1). In Act `1991-XXXIV`, eight missing point targets in § 37 remain an indexing issue. The snapshot contains their labels after a Markdown heading that ends the parser's section unit.

## Avt. in references to tax enforcement proceedings

Act `2017-CLIII` designates `Avt.` as its short name for use in other legislation in § 132. Act `2017-CL`, § 74/A(1), also defines it immediately after the year and number of the tax enforcement Act. In contrast, Act `2013-XXXVII`, § 27(3), introduces the same short name after the title alone. The parser inferred the host Act for this last declaration and dropped the abbreviation on merging the conflicting targets. [Official short name, § 132](https://github.com/lexifina/hungary-law/blob/b98b5f0ff1ffe560ff4118562596db1bd5062677/torvenyek/2017/2017-evi-cliii-torveny/132-paragrafus.md) · [Numbered declaration, § 74/A](https://github.com/lexifina/hungary-law/blob/b98b5f0ff1ffe560ff4118562596db1bd5062677/torvenyek/2017/2017-evi-cl-torveny-art/74-a-paragrafus.md) · [Title-only declaration, § 27](https://github.com/lexifina/hungary-law/blob/b98b5f0ff1ffe560ff4118562596db1bd5062677/torvenyek/2013/2013-evi-xxxvii-torveny/27-paragrafus.md)

In Act `2017-CL`, both § 76(2) and § 76(2a) refer to § 29(1) of `2017-CLIII`. Each list names point 6 and points 9–21. This branch's citation grammar emits the paragraph-level target for each list. The individual numbered points are present in the source snapshot. [Source provision, § 76](https://github.com/lexifina/hungary-law/blob/b98b5f0ff1ffe560ff4118562596db1bd5062677/torvenyek/2017/2017-evi-cl-torveny-art/76-paragrafus.md) · [Target provision, § 29](https://github.com/lexifina/hungary-law/blob/b98b5f0ff1ffe560ff4118562596db1bd5062677/torvenyek/2017/2017-evi-cliii-torveny/29-paragrafus.md)

Across six source provisions, 29 emitted references now name the tax enforcement Act. Three additional references resolve. Restricting the short name to an immediately following section also preserves four internal references in Act `2007-CXXIX`, § 17/D(1), and avoids adding a citation at the § 132 declaration itself.

Eight references from Act `2018-LXXXII`, § 169(1), now point to the correct Act and remain `miss_prov` in the pinned index. The cited points i–p of § 29(1) were present on 1 January 2019. Act `2019-LXXXI`, § 52, replaced the whole paragraph with a numbered list effective 1 January 2020. A lookup against the later edition cannot establish which current items correspond to those historical labels. [Amending provision, §§ 169(1) and 251(3)](https://njt.jog.gov.hu/jogszabaly/2018-82-00-00.0) · [Avt., January 2019](https://njt.jog.gov.hu/jogszabaly/2017-153-00-00.5) · [Avt., January 2020](https://njt.jog.gov.hu/jogszabaly/2017-153-00-00.8) · [Explanation of the change in numbering](https://njt.jog.gov.hu/jogszabaly/2019-81-K0-00)

## Locally defined two-part Act names

In Act 1993-XLVIII, § 4 introduces `Szolg. tv.` with the full identifier of Act 2009-LXXVI. In § 28 (4a), the short name directly qualifies `27. § (3)`. The old fallback found the same key in 1993-XLVIII. It now points to `2009-LXXVI` / `27/(3)`.

Use the short name only in its own Act and directly before a section or a coordinated group of section numbers. A conflicting, collective or title-only definition blocks the fallback. The rule does not infer a target from the presence of a matching provision. In particular, an explicit reference to an Act missing from this snapshot remains a missing Act.

On top of the Avt. correction, 218 references change Act. The old targets include 55 that resolved, 162 missing provisions and one missing Act. The new targets give 110 resolutions, 17 missing provisions and 91 missing Acts. This is a comparison of the generated identifiers. Amendment scope and historical editions require separate review.

## Sections cited directly after a government decree

The source for Act `2017-CL`, § 83(1)(a), names Government Decree 179/2023 immediately before a reference to § 23. The generator assigned that section to Act `2021-C`, which also has a § 23. In Act `1991-LXXXII`, § 18 point 32 similarly refers to § 63/A(2) of a government decree. The generator reported a missing provision in the host Act. Neither lookup reflects the instrument cited at the source. [Act 2017-CL, § 83](https://github.com/lexifina/hungary-law/blob/b98b5f0ff1ffe560ff4118562596db1bd5062677/torvenyek/2017/2017-evi-cl-torveny-art/83-paragrafus.md) · [Act 1991-LXXXII, § 18](https://github.com/lexifina/hungary-law/blob/b98b5f0ff1ffe560ff4118562596db1bd5062677/torvenyek/1991/1991-evi-lxxxii-torveny/18-paragrafus.md)

The generator records the section reference immediately following `Korm. rendelet` as outside the Act snapshot. A second form occurs in § 83(1)(a) and (3)(a) of Act `2017-CL` and § 15(a) of Act `2026-LXXIV`. In each provision, the decree introduces § 23. Sections 24 and 25 continue the same list. Each section and its list of paragraph and point labels ends in `szerinti`, with a comma before the next section. Paragraphs (3) and (4) later in the first list, and paragraph (3) in the other two, still belong to § 25 of the decree. [Act 2026-LXXIV, § 15](https://github.com/lexifina/hungary-law/blob/b98b5f0ff1ffe560ff4118562596db1bd5062677/torvenyek/2026/2026-evi-lxxiv-torveny/15-paragrafus.md)

The continuation rule requires consecutive section groups made up of citation labels, each ending in `szerinti`. Other intervening words or a new instrument end the match. The counts for `outside` describe references to instruments beyond this Act index. Checking whether the sections exist in the decree would require its own edition and provision index.

## Additional checks in the structural review branch

### Disjoint labels and incomplete matches

In Act 2005-CXXXV, § 15(1) e) and § 15(2) b), the point list for Act 2012-II, § 83 uses b)–e) and h)–i). Expanding the first through the last letter had added f) and g). Each range now expands separately. A free-standing point match also has to start at a full label. For example, the last character of `dm)` cannot name point m) of the source paragraph.

In Act 2010-CLXXXV, § 57(3) points to a group under § 56. This includes b), c), dc), df)–dm) and f)–i). The 15 targets include a vacant b). The mixed-list rule requires at least two distinct subpoints sharing an initial and a separate single-letter point. Hungarian digraphs such as `sz` and `zs` remain outside this inference. A short two-letter target can resolve to a nested key only when the parent exists under the cited container, agrees with the initial and is unique.

A numbered paragraph list can contain more than one range. Each adjacent ascending pair separated by a dash now expands up to the existing difference limit of 20. Suffixed, descending and over-limit pairs retain their endpoints. This recovers 930 in-scope paragraph references and two quoted ones in the isolated comparison with the upstream snapshot. Their presence says nothing about whether all of their targets are still in force.

### Definition lists and years

Act 1991-XXXIV, § 37 and Act 2008-LXVII, § 10 both contain decimal definition labels printed as Markdown headings. A run beginning with N.1 and N.2 can continue a section when it follows point N and is followed by point N+1. The parser also recognizes verified decimal groups in an uninterrupted top-level list. The local checks reject duplicate and skipped labels, deeper groups, embedded article sequences and repeated top-level numbering. The hierarchy is intentionally incomplete. In particular, Act 2005-CLXXXIII, § 2 has a repeated 9.6 label, which remains outside the new keys.

In the integrated snapshot this restores 14 formerly missing targets, refines six section-only targets and recovers 19 additional references. In Act 1991-XXXIV, § 37, points 23 and 31 have labels but no operative text. Act 1990-C, § 52 point 71 now reaches Act 2005-CLXXXIII, § 2 point 5.2 d).

A line starting with a full numbered Act citation keeps its year as citation text. The isolated test removes 101 spurious four-digit point keys in six Acts, including 96 in Act 2010-XV. A genuine point with a four-digit label is still accepted.

### Ownership in long lists and missing paragraph numbers

Act 2017-CLII, § 23(4) contains two separate lists of sections under Acts 1978-IV and 2012-C. The start of each list eventually falls outside the 180-character lookback window. Carry the explicitly numbered Act through consecutive section groups joined by punctuation or a list conjunction. Stop on intervening prose, line breaks or another named Act. The isolated change affects 109 targets at three source sites. Of these, 72 resolve, 31 point to absent Acts and six point to paragraphs of §§ 249 and 379 of 2012-C. The two section labels exist in this snapshot but have no operative text or indexed paragraphs.

A citation such as the two disjoint lists in 2005-CXXXV, § 15 can identify the section and the point letters without naming a paragraph. The resolver can recover the omitted paragraph only if the cited section has a single paragraph with lettered points, no competing top-level letters, and all cited letters occur in that paragraph. Both lists now reach § 83(1) of 2012-II. This structural inference affects 237 references at 77 sites, including four references to vacant points. Bare letters and incomplete lists are excluded. Review the intended historical edition and scope of the citation separately.

## Scope of local names and lists

The citation `Vtv. 36. § (1)` at § 2 of Act 2017-LXXIV refers to 2007-CVI.
Nvtv. in the same provision still refers to 2011-CXCVI. Vtv. has multiple
expansions in the snapshot. The fallback uses a numbered definition in the
same Act only after the declaration. Collective, title-only and conflicting
definitions block it. A known longer name or temporal modifier prevents the
parser from treating a qualified name as a plain one. An inline quotation in
an amending provision can still have a narrower scope than the surrounding
Act. Two cases for review are 1996-CXXIV § 79(2) and 2004-C § 28(6).

At 2011-LXVI § 21/A(1)(a), an explicit selection of sections names Kttv.
The host defines it at § 18(4) as 2011-CXCIX. The 202 references with a
section sign include 23 where the old host lookup found a coincidental
match. The rule leaves 22 unqualified references alone. Point (b) selects
provisions of Mt. instead. The rule checks a single point with an explicit
introductory formula and rejects intervening instrument names, sentence
boundaries and unnumbered section signs. It does not interpret exceptions
within that point.

A separate rule follows a comma-delimited list immediately after an Act
abbreviation, including a range or a group of joined sections. A bare
conjunction after the first section leaves the previous short-name policy
in place. A locally defined name could plausibly continue across that
conjunction or apply only to the first citation. The synthetic cases keep
that distinction visible. At 1995-LXXIII § 29(2), some correctly attributed
references still have no paragraph in the later edition of 1992-LXXXIV.

At § 20/A of Act 1988-I, both parent-child pairs belong under § 20(11).
The second target is `20/(11)/b/bc`. An earlier pass assigned the parent
alone to `20/A/b`. A continuation now requires a connector, one explicit
parent and an explicit list of subpoints with matching initials. The
parser keeps each group separate. In § 152/B(3) of Act 2000-C the
subsequent paragraphs stay under § 151.

## Act names inside an amending title

A provision can name the host Act explicitly, identify the amending Act
by its title and number, then list sections of the host. A different Act
named inside that title used to take ownership of the list. The correction
requires a host qualifier, a bounded amendment title containing a numbered
Act, the instrumental form of the amending Act and an immediately following
section group. It allows a comma before the first section. It does not infer
ownership from an amendment title alone or through quoted passages.

- At [1996-LVII § 95/K(1)](https://njt.jog.gov.hu/jogszabaly/1996-57-00-00.81),
  both the host and 2012-XXXVI have a key `40/(4)`. The amendment notes to
  §§ 40(4) and 95/K identify [2022-XVIII §§ 2–3](https://njt.jog.gov.hu/jogszabaly/2022-18-00-00).
  The target is the host's § 40(4).
- At [1995-CXVII § 89(1)](https://njt.jog.gov.hu/jogszabaly/1995-117-00-00.229),
  2010-CXXII occurs inside the title of 2016-LXVI. In the
  [original amending Act](https://njt.jog.gov.hu/jogszabaly/2016-66-00-00.0),
  § 24 adds the transitional provision and § 26 points 21–22 identify
  the three § 70 subpoints in the personal income tax Act. These historical
  targets remain missing in the pinned edition. No current substitute is
  inferred.

The comparison on the integrated branch changes 128 owners at 62 sites in
24 Acts. Ten old targets happened to have existing keys. After reassignment
113 references have keys and 15 remain unresolved. Some of those matches
are vacant. Key existence says nothing about applicability on a past date.

## Points directly under a suffixed section

At 1996-LVII § 76/A(d), a reference to points a–c is relative to § 76/A.
The first slash of a source path like `76/A/d` belongs to the section.
Using just the digits assigned all three references to § 76. Following
the original provision tree back to the enclosing section independently
accounts for 130 target changes across 77 sites. Sixteen old targets had
matching keys. After the correction 104 targets have keys, and 26 remain
missing. A relative citation can still depend on a surrounding context
that this parser does not represent.

## Comma and conjunction in a letter list

A comma can be followed by a conjunction before the next point label.
At 1996-LVII § 67(8), the first pair of labels belongs to § 67(7) and the
second to § 76(1). The point noun closes each list. Word endings before a
closing parenthesis must not absorb a later, genuine point. Two examples
are 1992-XLIV § 24/P(1)(a) and 2019-LXXX § 27(1)(d). Conjunctions identify
citation boundaries only. Their logical meaning is outside this index.

## Heading lookup with slashes

Act 2011-CXII, site `52/(1b)`, cites `24/B. alcím`. The unique heading already
has the label `alcim:24/B` under Chapter IV. Splitting its path at the last
slash discarded the number and returned only the suffix and title. A slash
in a short title could also hide an ordinary label.

The lookup now removes the heading's recorded parent path and compares the
remaining label. Distinct parents can still have the same child label. Such
matches stay separate so the resolver can report ambiguity. On the pinned
snapshot, 40 references from 38 sites now resolve to 27 distinct headings.
The provision keys and the number of references are unchanged.

## A bare heading can still be ambiguous

The citation at 1996-XXXVIII § 60/A(3) has label `cim:3`. One key has no
title and three others have the same number with different titles. The
titleless key used to pass the exact-key lookup before the resolver
considered its alternatives. This one citation now goes to
`results/ambiguous.jsonl`. The current model needs further context to
choose among these headings.

## Read by hand, and what they were

The samples below were read in the snapshot. Two of them were also read on the NJT page named. They are not counted as defects in the Acts.

| What the first pass showed | What it is |
|---|---|
| Jat. 34. § (2) a) → `46. § (1)` of the 2010 Act, and b) → `49. § (1)` | The chapeau names the 1987. évi XI. törvény. The snapshot does not contain that repealed Act. On NJT's page for the 2010 Act, the current 46. § is a repeal note: it lost force under 12. § (2). The same for the shape of 49. §. |
| Btk. 83. § (1) → Be. 82. § (2) | Same-Act citation of Btk. 82. § (2), which is in the snapshot. The Be. is named for Chapter XCIX only. |
| Fundamental Law, closing point 2 → 1949. évi XX. törvény 19. § (3) a) and 24. § (3) | The former Constitution, the Act under which the Fundamental Law was adopted. Not in this snapshot. |
| Pp. 630 → 1952. évi III. törvény | The former civil procedure, in a transitional provision. Not in this snapshot. |

Nobody is being told of a defect in the live text on the strength of this pass. The unresolved file is still large (see the README). A miss there is a failure of this model to find a provision, which includes parser misses that were not in the sample. It is not, by itself, a report that the statute book is wrong.

## Known limits that still add misses

- A paragraph cited as `(1)` of a section whose snapshot body is empty. Some of those files are repeal notes that the snapshot did not keep. The section key exists (`hit_vacant` when the citation names the section). A citation of `(1)` inside an empty file is `miss_prov`.
- Points inside an annex, and `N. melléklet` when the filename is not `melleklet-N`.
- An annex printed after the last § of a section file is not a provision (there is no `melleklet:` node for it), and a Rész or row inside it does not resolve.
- Chapters of an Act absent from the snapshot, including chapters XVII and XVIII of `1978-IV` cited by Tpvt. § 34/A(a).
- A záró pont of the Fundamental Law is one node. `(2)` of closing point 19 is not a separate provision, so `(2)–(5) bekezdés` inside that point does not resolve.
- A quoted treaty printed as the body of a section (`hiteles … nyelvű szövege`, `hivatalos fordítás`, or `egyezmény szövege`) has its citations set aside (`quoted` in the summary), on the same idea as lean-canadian-law's quoted-text class. Its internal Cím and Czikk lines are not provisions of the Act.

## What would change the counts

A later snapshot, a fix for annex rows, or a rule that a section with no numbered paragraph still answers a citation of `(1)`, would move numbers between `hit`, `hit_vacant` and `miss_prov`. The Lean theorems are the check that the lists in `HuLaw/Gen` match the index. They do not re-read the snapshot.
