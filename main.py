#!/usr/bin/env python3
"""Copy the pre-rendered 5 Dec 2026 news page to the output directory.

Standard library only: the image itself is rendered at build time by
gen.py (PIL) and committed as entry.png next to this file.
"""
import os
import shutil


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    os.makedirs(out_dir, exist_ok=True)
    destination = os.path.join(out_dir, "entry.png")
    if os.path.abspath(source) != os.path.abspath(destination):
        shutil.copyfile(source, destination)
    print(destination)


if __name__ == "__main__":
    main()
