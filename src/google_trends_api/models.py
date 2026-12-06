"""Response model returned by every client method."""

from __future__ import annotations

import json
from collections.abc import Iterator
from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class TrendsResult:
    """Thin wrapper around a JSON response from the API.

    ``raw`` always holds the full, unmodified response so nothing the API
    returns is ever hidden from you.
    """

    raw: Any = field(repr=False)

    @property
    def status(self) -> str | None:
        """The ``status`` field of the response (for example ``"success"``), if present."""
        if isinstance(self.raw, dict):
            value = self.raw.get("status")
            return None if value is None else str(value)
        return None

    @property
    def data(self) -> Any:
        """The ``data`` field if the response has one, otherwise the whole response."""
        if isinstance(self.raw, dict) and "data" in self.raw:
            return self.raw["data"]
        return self.raw

    def get(self, key: str, default: Any = None) -> Any:
        """Read a top-level key of the response."""
        if isinstance(self.raw, dict):
            return self.raw.get(key, default)
        return default

    def to_json(self, indent: int | None = 2) -> str:
        """Serialise the response back to a JSON string."""
        return json.dumps(self.raw, indent=indent, ensure_ascii=False)

    def __getitem__(self, key: Any) -> Any:
        return self.raw[key]

    def __iter__(self) -> Iterator[Any]:
        if isinstance(self.raw, (dict, list)):
            return iter(self.raw)
        raise TypeError("response is not iterable")

    def __len__(self) -> int:
        return len(self.raw) if isinstance(self.raw, (dict, list)) else 0
