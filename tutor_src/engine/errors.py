"""Errors raised while parsing tutor chapter sources."""

from __future__ import annotations


class ContentError(ValueError):
    """A chapter source violated the content rules."""

    def __init__(self, message: str, *, path: str | None = None, line: int | None = None) -> None:
        self.path = path
        self.line = line
        prefix = []
        if path:
            prefix.append(path)
        if line is not None:
            prefix.append(f"line {line}")
        loc = ":".join(prefix)
        super().__init__(f"{loc}: {message}" if loc else message)
