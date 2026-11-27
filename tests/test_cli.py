import io
import subprocess
import sys
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

from naturabuy_ai_manager.__main__ import main

SRC = Path(__file__).resolve().parents[1] / "src"


class CliTests(unittest.TestCase):
    def test_version(self):
        result = subprocess.run(
            [sys.executable, "-m", "naturabuy_ai_manager", "--version"],
            cwd=SRC,
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), "naturabuy-ai-manager 0.1.0")

    def test_doctor_with_prerequisites(self):
        output = io.StringIO()
        with patch("shutil.which", return_value="/example/git"), redirect_stdout(output):
            self.assertEqual(main(["doctor"]), 0)
        self.assertIn("prérequis satisfaits", output.getvalue())

    def test_doctor_without_git(self):
        output = io.StringIO()
        with patch("shutil.which", return_value=None), redirect_stdout(output):
            self.assertEqual(main(["doctor"]), 1)
        self.assertIn("Git : introuvable", output.getvalue())

    def test_doctor_with_older_python(self):
        output = io.StringIO()
        with (
            patch("sys.version_info", (3, 9)),
            patch("shutil.which", return_value="/example/git"),
            redirect_stdout(output),
        ):
            self.assertEqual(main(["doctor"]), 1)
        self.assertIn("Python 3.10 minimum requis", output.getvalue())

    def test_unknown_command(self):
        result = subprocess.run(
            [sys.executable, "-m", "naturabuy_ai_manager", "unknown"],
            cwd=SRC,
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 2)
        self.assertIn("invalid choice", result.stderr)


if __name__ == "__main__":
    unittest.main()
