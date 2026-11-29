"""Black-box tests for the healthcheck script of the setup skill.

Each test runs the script as a user would, with a PATH that we control.
Run: python3 -I -m unittest discover -s tests
"""

import os
import stat
import subprocess
import sys
import tempfile
import unittest

SCRIPT = os.path.join(
    os.path.dirname(__file__), "..", "skills", "core", "setup", "scripts", "healthcheck.py"
)


def run(path_dirs):
    env = {"PATH": os.pathsep.join(path_dirs), "HOME": tempfile.gettempdir()}
    return subprocess.run(
        [sys.executable, "-I", SCRIPT], env=env, capture_output=True, text=True
    )


def fake_tool(directory, name, stdout):
    path = os.path.join(directory, name)
    with open(path, "w") as f:
        f.write(f"#!/bin/sh\necho '{stdout}'\n")
    os.chmod(path, os.stat(path).st_mode | stat.S_IXUSR)


class Treehouse(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.bin = tmp.name

    def test_installed_reports_ok_with_version(self):
        fake_tool(self.bin, "treehouse", "v9.9.9")
        result = run([self.bin])
        self.assertEqual(result.returncode, 0)
        self.assertIn("ok:   treehouse v9.9.9", result.stdout)

    def test_missing_reports_fail_with_install_link(self):
        result = run([self.bin])
        self.assertEqual(result.returncode, 1)
        self.assertIn("FAIL: treehouse is not installed", result.stdout)
        self.assertIn("https://github.com/kunchenguid/treehouse#install", result.stdout)


if __name__ == "__main__":
    unittest.main()
