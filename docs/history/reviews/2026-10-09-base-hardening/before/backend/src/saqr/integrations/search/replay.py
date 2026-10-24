"""Controlled search replay used by tests and the labelled demo."""

from __future__ import annotations

from typing import Any


class DisabledSearchAdapter:
    def search(self, *, query: str, case_id: str) -> list[dict[str, Any]]:
        return []


class ReplaySearchAdapter:
    def __init__(self, results: list[dict[str, Any]]) -> None:
        self.results = results

    def search(self, *, query: str, case_id: str) -> list[dict[str, Any]]:
        return [{**item, "query": query, "case_id": case_id, "data_label": "development_fixture"} for item in self.results]
