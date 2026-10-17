#!/usr/bin/env python3
"""Measure the worst-case portrait image payload and fallback availability."""

import json
from pathlib import Path


root = Path.cwd()
fallback = root / "assets/img/prof_pic.png"
variants = [
    (480, root / "assets/img/prof_pic-480.webp"),
    (800, root / "assets/img/prof_pic-800.webp"),
]
available = [(width, path, path.stat().st_size) for width, path in variants if path.is_file()]
fallback_bytes = fallback.stat().st_size if fallback.is_file() else 0

# Measure the largest responsive file because that is the highest transfer a
# supported viewport should need; before variants exist, the live PNG is used.
portrait_bytes = max((size for _, _, size in available), default=fallback_bytes)
largest_width = max((width for width, _, _ in available), default=0)

print(
    json.dumps(
        {
            "portrait_payload_bytes": portrait_bytes,
            "portrait_asset_available": int(portrait_bytes > 0),
            "png_fallback_available": int(fallback_bytes > 0),
            "responsive_variant_count": len(available),
            "largest_variant_width": largest_width,
            "fallback_png_bytes": fallback_bytes,
        },
        sort_keys=True,
    )
)
