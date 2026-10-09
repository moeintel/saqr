"""Controlled search replay used by tests and the labelled demo."""

from __future__ import annotations

from typing import Any


class DisabledSearchAdapter:
    provider = 'unconfigured'
    def search(self, *, query: str, case_id: str) -> list[dict[str, Any]]:
        return []


class ReplaySearchAdapter:
    provider = 'replay'
    def __init__(self, results: list[dict[str, Any]]) -> None:
        self.results = results

    def execute(self, kind, *, query='', url='', case_id=''):
        results = self.results if kind == 'search' else [item for item in self.results if (item.get('source_uri') or item.get('website')) == url]
        return {'sources': [{'url': item.get('source_uri') or item.get('website'), 'title': item.get('source_label') or item['name'], 'text': item.get('passage', ''), 'type': 'page' if kind == 'read' else 'search_excerpt'} for item in results], 'links': [], 'credits': 0}

    def search(self, *, query: str, case_id: str) -> list[dict[str, Any]]:
        return [{**item, "query": query, "case_id": case_id, "data_label": "development_fixture"} for item in self.results]
