# Contributing

The public repository is <https://github.com/szilagyipal/lean-hungarian-law>.

This tree is the structure of Hungarian Acts: provision identifiers, hierarchy, and citation targets. It does not contain the wording of any statute.

## Build

Lean 4.23.0, no Mathlib. Python 3, standard library only.

```sh
sh tools/build-sequential.sh
```

That builds `HuLaw.Basic`, `HuLaw.Smoke`, every file in `HuLaw/Keys`, then every file in `HuLaw/Gen`, one process at a time, and finishes with `lake build`. The root `lake build` checks the handwritten core only. The statute-book proofs are the `HuLaw/Gen` shards. Details and the snapshot commit are in `REPRODUCE.md`.

`python3 tools/generate.py golden` checks the citation and heading cases. `python3 tools/generate.py emit` rewrites the generated files from a local snapshot and runs `python3 tools/check_keys.py`. The check fails if a provision key or a results field is over its cap or reads as a sentence. Heading titles are capped at 80 characters. Official Act titles in `results/editions.jsonl` are capped at 200.

## Never commit statute text

Do not commit text taken from the Nemzeti Jogszabálytár, from <https://njt.jog.gov.hu>, or from the Lexifina snapshot. The NJT terms forbid bulk download and forbid building a database or a collected edition from text taken off the service. `src-data/` is gitignored. A heading key is a number or label plus, at most, a short title. A Könyv, Rész, Cím, Fejezet or alcím key must not carry an article, a treaty sentence, or a point such as `(b) …`. If a change would put operative wording into `HuLaw/`, `results/`, or the history of `main`, do not open the pull request.

## Parser miss or a real defect

`results/unresolved.jsonl` is a list of citations this model did not resolve. Most of those rows are limits of the parser or of the snapshot: a repealed Act that is not in the snapshot, a range inside an annex, an empty section file, a suffix the grammar did not keep. `CORRECTIONS.md` is the log of misreadings that were found by reading a sample.

Open an issue, or a pull request that changes `tools/hu_law.py`, when a row is a parser miss: the citation names a provision that is in the snapshot and the script pointed somewhere else or nowhere. Include the Act id, the site, the `raw` citation, and the key it should have resolved to. Do not paste the surrounding section.

A real defect in the statute is a different report. It is a citation which, read in the consolidated text, names a provision that is not there, and which would change what a person must do. This repository does not make that report. Pál Szilágyi is the person to read such a row first. The Ministry of Justice is the body that can amend an Act, and only after a person has confirmed the miss in the published text.

## Pull requests

Work on a branch. Run `python3 tools/generate.py golden` and `python3 tools/check_keys.py`. If you regenerate files, run `sh tools/build-sequential.sh` and say so in the pull request. Describe the grammar you changed and one citation that shows it. Do not add statute wording to the diff.
