"""Check valid and invalid language constructs against a TOML reader."""

import unittest
from pathlib import Path

import tomli

from src.translator import translate

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


class LanguageTests(unittest.TestCase):
    """Cover syntax, evaluation and TOML structure."""

    def check_document(self, source, expected):
        """Compare decoded TOML rather than formatting."""
        self.assertEqual(tomli.loads(translate(source)), expected)

    def test_numbers(self):
        """Check signs, zero and multiple digits."""
        self.check_document(
            "$[a:0, b:-0, c:+0, d:123, e:-25, f:+78]",
            dict(a=0, b=0, c=0, d=123, e=-25, f=78),
        )

    def test_comments_and_strings(self):
        """Ignore comments outside strings only."""
        self.check_document(
            '{{!-- start\n--}}$[let: @"{{!-- текст --}}",'
            ' empty: @"", path: {{!-- skip --}} @"a\\b"]',
            {"let": "{{!-- текст --}}", "empty": "", "path": "a\\b"},
        )

    def test_nested_constants(self):
        """Reuse dictionaries without leaking declarations into TOML."""
        inner = {"key": {"key": "чай"}}
        self.check_document(
            'let word = @"чай"; let alias = ^{word};'
            'let box = $[key:$[key:^{alias}]];'
            'let root = $[one:^{box}, two:^{box}, blank:$[]]; ^{root}',
            {"one": inner, "two": inner, "blank": {}},
        )

    def test_empty(self):
        """Allow an empty document mapping."""
        self.check_document("$[]", {})

    def test_invalid_syntax(self):
        """Reject malformed tokens, separators and declarations."""
        invalid = (
            "", "1", "$[a:01]", "$[a:-00]", "$[a:+]", "$[a:1.5]",
            "$[A:1]", "$[a1:1]", "$[bad_key:2]", "$[я:3]",
            '$[a:"text"]', '$[a:@"open]', "$[a:1,]", "$[a:1 b:2]",
            "$[a:$[b:1]", "$[a:^{x]", "$[a:]", "$[] $[]", "{{!--",
            "let a=1 $[]", "leta=1; $[]", "let a=1;", "$[a:1] tail",
        )
        for source in invalid:
            with self.subTest(source=source), self.assertRaises(ValueError):
                translate(source)

    def test_semantic_errors(self):
        """Reject unknown names and duplicate bindings or keys."""
        invalid = {
            "let a=^{b}; let b=1; $[]": "Неизвестная",
            "$[a:$[b:^{x}]]": "Неизвестная",
            "let x=1; let x=2; $[]": "Повторная",
            "$[a:$[b:1,b:2]]": "Повторный",
        }
        for source, message in invalid.items():
            with self.subTest(source=source):
                with self.assertRaisesRegex(ValueError, message):
                    translate(source)

    def test_examples(self):
        """Translate each demonstration and check its domain data."""
        expected = {
            "server": {"host": "localhost", "port": 8080},
            "weather": {
                "city": "Москва", "night": {"minimum": -12, "wind": 4}
            },
            "library": {"shelf": {
                "copies": 3,
                "book": {"title": "Война и мир", "author": "Лев Толстой"},
            }},
        }
        for name, result in expected.items():
            path = EXAMPLES / f"{name}.conf"
            with self.subTest(name=name):
                self.check_document(path.read_text(encoding="utf-8"), result)
