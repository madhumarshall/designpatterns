from __future__ import annotations

import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent
CATALOG_PATH = ROOT / "data" / "patterns.json"


class CatalogError(RuntimeError):
    pass


class PatternCatalog:
    def __init__(self) -> None:
        try:
            raw = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise CatalogError(f"Could not load pattern catalog: {exc}") from exc
        self.groups = raw.get("groups", [])
        self.patterns = [
            {**pattern, "group": group["name"]}
            for group in self.groups
            for pattern in group.get("items", [])
        ]
        self.by_id = {pattern["id"]: pattern for pattern in self.patterns}
        ids = [pattern["id"] for pattern in self.patterns]
        if len(ids) != len(set(ids)):
            raise CatalogError("Pattern IDs must be unique.")
        if len(self.patterns) != 23:
            raise CatalogError(f"Expected 23 patterns, found {len(self.patterns)}.")

    def validate_program_keys(self, keys: set[str]) -> None:
        missing = set(self.by_id) - keys
        extra = keys - set(self.by_id)
        if missing or extra:
            raise CatalogError(
                f"Program catalog mismatch; missing={sorted(missing)}, extra={sorted(extra)}"
            )
