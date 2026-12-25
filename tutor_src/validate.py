#!/usr/bin/env python3
"""Compatibility wrapper for the tutor validators package."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tutor_src.validators.__main__ import main  # noqa: E402

if __name__ == "__main__":
    raise SystemExit(main())
