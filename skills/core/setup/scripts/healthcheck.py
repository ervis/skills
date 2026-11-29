#!/usr/bin/env python3
"""Check that this machine has what the ezskills skills need.

Prints one line per check, "ok" or "FAIL", and exits 1 if any check fails.
A failed check says how to fix it; this script does not install anything.

Linux first, also macOS. Standard library only; run with `python3 -I`.
"""

import shutil
import subprocess
import sys


def check_treehouse():
    """treehouse: pool of git worktrees for parallel agents."""
    path = shutil.which("treehouse")
    if path is None:
        return False, (
            "treehouse is not installed. Install it: "
            "https://github.com/kunchenguid/treehouse#install"
        )
    try:
        out = subprocess.run(
            [path, "--version"], capture_output=True, text=True, timeout=10
        )
        version = out.stdout.strip()
    except (OSError, subprocess.SubprocessError):
        version = ""
    return True, f"treehouse {version}".rstrip()


CHECKS = [check_treehouse]


def main():
    failed = False
    for check in CHECKS:
        passed, message = check()
        print(f"{'ok:  ' if passed else 'FAIL:'} {message}")
        failed = failed or not passed
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
