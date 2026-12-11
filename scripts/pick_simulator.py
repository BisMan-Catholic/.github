#!/usr/bin/env python3
"""Print the UDID of the newest available simulator whose name matches a pattern.

Usage: xcrun simctl list devices available -j | pick_simulator.py PATTERN [--name]

PATTERN is a regular expression matched against the whole device name, for
example 'iPhone \\d+ Pro' or 'iPhone \\d+ Pro Max'. Newer runtimes win, then
higher model numbers. Prints nothing (and exits 0) when no device matches, so
the caller decides whether that's an error. --name prints the device name
instead of the UDID.
"""

from __future__ import annotations

import json
import re
import sys


def numbers(text: str) -> list[int]:
    return [int(x) for x in re.findall(r"\d+", text)]


def pick(data: dict, pattern: str) -> dict | None:
    runtimes = sorted(data.get("devices", {}), key=numbers, reverse=True)
    for runtime in runtimes:
        found = [
            d
            for d in data["devices"][runtime]
            if d.get("isAvailable", True) and re.fullmatch(pattern, d["name"])
        ]
        if found:
            return max(found, key=lambda d: numbers(d["name"]))
    return None


def main() -> int:
    if len(sys.argv) < 2:
        print(__doc__, file=sys.stderr)
        return 2
    device = pick(json.load(sys.stdin), sys.argv[1])
    if device:
        print(device["name"] if "--name" in sys.argv[2:] else device["udid"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
