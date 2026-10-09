"""Filesystem mailbox for safe correspondence testing."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


class SandboxMailbox:
    def __init__(self, path: str | Path, *, uncertain_intent_keys: set[str] | None = None) -> None:
        self.path = Path(path)
        self.path.mkdir(parents=True, exist_ok=True)
        self.uncertain_intent_keys = uncertain_intent_keys or set()

    def send(self, *, intent_key: str, payload: dict[str, Any]) -> dict[str, Any]:
        provider_id = f"sandbox-{intent_key}"
        record = {"provider_id": provider_id, "intent_key": intent_key, "payload": payload}
        destination = self.path / f"{intent_key}.json"
        if intent_key in self.uncertain_intent_keys:
            destination.write_text(json.dumps({**record, "delivery": "uncertain"}, indent=2), encoding="utf-8")
            return {"status": "uncertain", "provider_id": None}
        destination.write_text(json.dumps({**record, "delivery": "sent"}, indent=2), encoding="utf-8")
        return {"status": "sent", "provider_id": provider_id}

    def reconcile(self, *, intent_key: str) -> dict[str, Any]:
        destination = self.path / f"{intent_key}.json"
        if not destination.exists():
            return {"status": "not_found", "provider_id": None}
        record = json.loads(destination.read_text(encoding="utf-8"))
        return {"status": record.get("delivery", "unknown"), "provider_id": record.get("provider_id")}
