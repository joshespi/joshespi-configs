#!/usr/bin/env python3
"""Save a SponsorBlock settings export as config.json with secrets removed.

SponsorBlock's userID is a private login token and payments.licenseKey is a paid
license key, so neither must ever be committed.

Usage:
    python3 save.py SponsorBlockConfig_<date>.json
"""

import argparse
import json
import sys
from pathlib import Path

CONFIG = Path(__file__).with_name("config.json")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("export", type=Path, help="SponsorBlock export file")
    args = parser.parse_args()

    try:
        data = json.loads(args.export.read_text(encoding="utf-8"))
    except FileNotFoundError:
        sys.exit(f"Export file not found: {args.export}")

    data.pop("userID", None)
    data.get("payments", {}).pop("licenseKey", None)
    CONFIG.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print(f"Written: {CONFIG}")


if __name__ == "__main__":
    main()
