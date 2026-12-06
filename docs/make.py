#!/usr/bin/env python
"""Build the MimoSynth Sphinx documentation."""

from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

DOCS_DIR = Path(__file__).resolve().parent
BUILD_DIR = DOCS_DIR / "_build"


def main() -> int:
    target = "html" if len(sys.argv) < 2 else sys.argv[1]

    if target == "clean":
        shutil.rmtree(BUILD_DIR, ignore_errors=True)
        return 0

    if target == "help":
        print(__doc__)
        return 0

    valid_targets = {
        "html",
        "dirhtml",
        "latex",
        "latexpdf",
        "text",
        "man",
        "changes",
        "linkcheck",
        "doctest",
    }
    if target not in valid_targets:
        print(f"Unknown target: {target}", file=sys.stderr)
        return 2

    output_dir = BUILD_DIR / target
    output_dir.mkdir(parents=True, exist_ok=True)

    subprocess.run(
        [
            "sphinx-build",
            "-W",
            "--keep-going",
            "-b",
            target,
            str(DOCS_DIR),
            str(output_dir),
        ],
        check=True,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
