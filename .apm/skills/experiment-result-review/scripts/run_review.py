#!/usr/bin/env python
"""Thin entry point the skill invokes; shells to the real CLI.

All logic lives in `src/adaptyv_review_agent/` — this script only forwards
arguments so the skill has a stable command to call.
"""

import subprocess
import sys


def main() -> int:
    return subprocess.call([sys.executable, "-m", "adaptyv_review_agent", "review", *sys.argv[1:]])


if __name__ == "__main__":
    raise SystemExit(main())
