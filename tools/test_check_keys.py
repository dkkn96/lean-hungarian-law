"""Synthetic checks for string validation in generated Lean modules."""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

from tools.check_keys import check_tree  # noqa: E402


PROSE = (
    "A person must follow this invented sample instruction until the required "
    "event has finished."
)


def write_fixture(
    root: Path,
    *,
    ref_fields: dict[str, str] | None = None,
    index_value: str = '"2013-V"',
) -> None:
    fields = ref_fields or {
        "site": '"1"',
        "targetAct": '"2013-V"',
        "target": '"section:1"',
    }
    (root / "HuLaw" / "Keys").mkdir(parents=True)
    (root / "HuLaw" / "Gen").mkdir(parents=True)
    (root / "results").mkdir()
    (root / "HuLaw" / "Keys" / "Synthetic.lean").write_text(
        'def p : Array String := #["1"]\n', encoding="utf-8"
    )
    (root / "HuLaw" / "Gen" / "S000.lean").write_text(
        "import HuLaw.Basic\n"
        "-- A quote in a comment must not start a Lean string: \"\n"
        "def refs : Array Ref := #[\n"
        f"  {{ site := {fields['site']}, targetAct := {fields['targetAct']}, "
        f"target := {fields['target']}, actPos := 0, provPos := 0 }},\n"
        "]\n",
        encoding="utf-8",
    )
    (root / "HuLaw" / "Index.lean").write_text(
        f"def actKeys : Array String := #[{index_value}]\n", encoding="utf-8"
    )


class GeneratedStringChecks(unittest.TestCase):
    def test_clean_fixture_and_comment_quote(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            write_fixture(root)
            self.assertEqual(check_tree(root), [])

    def test_prose_in_each_ref_field_is_reported_without_value(self) -> None:
        for field in ("site", "targetAct", "target"):
            with self.subTest(field=field):
                values = {
                    "site": '"1"',
                    "targetAct": '"2013-V"',
                    "target": '"section:1"',
                }
                values[field] = f'"{PROSE}"'
                with tempfile.TemporaryDirectory() as temp:
                    root = Path(temp)
                    write_fixture(root, ref_fields=values)
                    problems = check_tree(root)
                self.assertEqual(len(problems), 1)
                self.assertIn(field, problems[0])
                self.assertNotIn(PROSE, problems[0])

    def test_prose_in_index_string_is_reported(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            write_fixture(root, index_value=f'"{PROSE}"')
            problems = check_tree(root)
        self.assertEqual(len(problems), 1)
        self.assertIn("HuLaw/Index.lean", problems[0])
        self.assertNotIn(PROSE, problems[0])

    def test_bad_escape_is_reported_without_value(self) -> None:
        fields = {
            "site": '"1"',
            "targetAct": '"2013-V"',
            "target": '"bad\\qescape"',
        }
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            write_fixture(root, ref_fields=fields)
            problems = check_tree(root)
        self.assertEqual(len(problems), 1)
        self.assertIn("unsupported escape", problems[0])
        self.assertNotIn("bad", problems[0])

    def test_unterminated_generated_string_is_reported(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            write_fixture(root)
            path = root / "HuLaw" / "Gen" / "S000.lean"
            with path.open("a", encoding="utf-8") as file:
                file.write('def broken := "unfinished')
            problems = check_tree(root)
        self.assertEqual(len(problems), 1)
        self.assertIn("unterminated string", problems[0])
        self.assertNotIn("unfinished", problems[0])

    def test_title_bound_applies_to_the_entire_leaf(self) -> None:
        for location in ("Keys/Synthetic", "Gen/S000"):
            for count in (80, 81):
                with self.subTest(location=location, count=count), tempfile.TemporaryDirectory() as temp:
                    root = Path(temp)
                    write_fixture(root)
                    path = root / "HuLaw" / (location + ".lean")
                    title = "A" * 40 + "/" + "B" * (count - 41)
                    path.write_text(f'def p := "fejezet:I/alcim:24/B {title}"\n', encoding="utf-8")
                    problems = check_tree(root)
                    self.assertEqual(len(problems), int(count > 80))
                    self.assertNotIn(title, str(problems))

    def test_child_title_does_not_count_towards_parent(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            write_fixture(root)
            path = root / "HuLaw" / "Keys" / "Synthetic.lean"
            title = "A" * 80
            path.write_text(f'def p := "fejezet:I {title}/alcim:24/B {title}"\n', encoding="utf-8")
            self.assertEqual(check_tree(root), [])

    def test_keys_lexical_errors_are_not_silently_skipped(self) -> None:
        for malformed in ('"bad\\qescape"', '"unfinished', '/- unclosed', '"line\nbreak"'):
            with self.subTest(malformed=malformed), tempfile.TemporaryDirectory() as temp:
                root = Path(temp)
                write_fixture(root)
                path = root / "HuLaw" / "Keys" / "Synthetic.lean"
                path.write_text("def p := " + malformed, encoding="utf-8")
                problems = check_tree(root)
                self.assertEqual(len(problems), 1)
                self.assertIn("Keys/Synthetic.lean:1", problems[0])
                self.assertNotIn(malformed, problems[0])

    def test_nested_comments_and_escapes(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            write_fixture(root)
            path = root / "HuLaw" / "Keys" / "Synthetic.lean"
            path.write_text(f'/- /- "{PROSE}" -/ -/\ndef p := "1/\\"\\\\B"\n', encoding="utf-8")
            self.assertEqual(check_tree(root), [])


if __name__ == "__main__":
    unittest.main()
