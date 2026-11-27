#!/usr/bin/env python3
"""Print the Untrap import string for settings.json (or decode an export back into it).

Untrap imports/exports settings as base64-encoded compact JSON. settings.json keeps
the readable form so git diffs show which toggles changed.

Usage:
    python3 encode.py              # print import string to paste into Untrap
    python3 encode.py --decode STR # write an Untrap export string to settings.json
"""

import argparse
import base64
import json
import sys
from pathlib import Path

SETTINGS = Path(__file__).with_name("settings.json")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--decode", metavar="STR", help="Untrap export string to save")
    args = parser.parse_args()

    if args.decode:
        data = json.loads(base64.b64decode(args.decode.strip()))
        SETTINGS.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
        print(f"Written: {SETTINGS}")
    else:
        try:
            data = json.loads(SETTINGS.read_text(encoding="utf-8"))
        except FileNotFoundError:
            sys.exit(f"Settings file not found: {SETTINGS}")
        compact = json.dumps(data, separators=(",", ":"), ensure_ascii=False)
        print(base64.b64encode(compact.encode("utf-8")).decode("ascii"))


if __name__ == "__main__":
    main()
