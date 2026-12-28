#!/usr/bin/env python3
"""Applies the Radium changes to a helium-linux checkout, before it is built.

apply.py <checkout> [revision]: the revision is only part of the file names of a release.
"""

import shutil
import sys
from pathlib import Path

from brand import brand

ROOT = Path(__file__).resolve().parent


def lines(path):
    return [line for line in path.read_text().splitlines() if line.strip()]


def main():
    helium = Path(sys.argv[1]) / "helium-chromium"

    series_path = helium / "patches/series"
    series = series_path.read_text().splitlines()
    for patch in lines(ROOT / "drop.txt"):
        if patch not in series:
            sys.exit(f"{patch} is not in Helium's series, update drop.txt")
        series.remove(patch)

    target = helium / "patches/radium"
    target.mkdir()
    for patch in sorted((ROOT / "patches").glob("*.patch")):
        shutil.copy(patch, target)
        series.append(f"radium/{patch.name}")
    series_path.write_text("\n".join(series) + "\n")

    flags_path = helium / "flags.gn"
    flags = dict(line.split("=", 1) for line in lines(flags_path))
    flags |= dict(line.split("=", 1) for line in lines(ROOT / "flags.gn"))
    flags_path.write_text("".join(f"{k}={v}\n" for k, v in flags.items()))

    brand(Path(sys.argv[1]), sys.argv[2] if len(sys.argv) > 2 else "1")


if __name__ == "__main__":
    main()
