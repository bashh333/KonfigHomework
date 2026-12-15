"""Check command-line behavior in a temporary directory."""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import tomli


def invoke(source, *options):
    """Run the same module as the Makefile."""
    return subprocess.run(
        [sys.executable, "-m", "src", *options],
        input=source, capture_output=True, encoding="utf-8", check=False,
        cwd=Path(__file__).resolve().parents[1],
    )


class CommandTests(unittest.TestCase):
    """Verify status codes, diagnostics and file output."""

    def setUp(self):
        """Create a disposable output path."""
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.output = Path(folder.name) / "мой файл.toml"

    def test_output(self):
        """Write TOML only to the selected file."""
        result = invoke('$[name:@"тест"]', "--output", self.output)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse(result.stdout)
        data = self.output.read_text(encoding="utf-8")
        self.assertEqual(tomli.loads(data), {"name": "тест"})

    def test_bad_input(self):
        """Preserve existing content and locate the error."""
        self.output.write_text("old", encoding="utf-8")
        result = invoke("$[\na:?]", "-o", self.output)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("2:3", result.stderr)
        self.assertEqual(self.output.read_text(encoding="utf-8"), "old")

    def test_missing_option(self):
        """Require the output option."""
        self.assertNotEqual(invoke("$[]").returncode, 0)

    def test_bad_path(self):
        """Reject a directory as the destination."""
        result = invoke("$[]", "-o", self.output.parent)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Ошибка", result.stderr)
