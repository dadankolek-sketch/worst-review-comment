#!/usr/bin/env python3
"""Tests for main.py."""

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

REPO = Path(__file__).resolve().parent
MAIN = REPO / "main.py"
COMMENT = (
    "LGTM. Approved so it stops being in my queue. "
    "If it breaks, the diff is in the history."
)


class MainTest(unittest.TestCase):
    def run_main(self, env_extra=None):
        env = os.environ.copy()
        env.pop("MAKEFUN_OUTPUT_DIR", None)
        if env_extra:
            env.update(env_extra)
        return subprocess.run(
            [sys.executable, str(MAIN)],
            cwd=str(REPO),
            env=env,
            capture_output=True,
            text=True,
        )

    def test_writes_one_line_to_empty_dir(self):
        with tempfile.TemporaryDirectory() as tmp:
            empty = Path(tmp)
            proc = self.run_main({"MAKEFUN_OUTPUT_DIR": str(empty)})
            self.assertEqual(proc.returncode, 0, proc.stderr)

            entry = empty / "entry.txt"
            self.assertTrue(entry.is_file())

            lines = entry.read_text(encoding="utf-8").splitlines()
            self.assertEqual(len(lines), 1)
            self.assertEqual(lines[0], COMMENT)
            self.assertGreaterEqual(len(lines[0]), 1)
            self.assertLessEqual(len(lines[0]), 160)

    def test_rejects_empty_comment(self):
        with tempfile.TemporaryDirectory() as tmp:
            with mock.patch.dict(os.environ, {"MAKEFUN_OUTPUT_DIR": tmp}):
                import main as m

                with mock.patch.object(m, "COMMENT", ""):
                    self.assertEqual(m.main(), 1)

    def test_rejects_too_long_comment(self):
        with tempfile.TemporaryDirectory() as tmp:
            with mock.patch.dict(os.environ, {"MAKEFUN_OUTPUT_DIR": tmp}):
                import main as m

                with mock.patch.object(m, "COMMENT", "x" * 161):
                    self.assertEqual(m.main(), 1)


if __name__ == "__main__":
    unittest.main()
