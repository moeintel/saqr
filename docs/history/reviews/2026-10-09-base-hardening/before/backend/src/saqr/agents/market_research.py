"""Market Research Agent: discover supplier candidates with provenance."""

from __future__ import annotations

from typing import Any, Protocol


ROLE = "Market Research Agent"
AUTHORITY = "Investigate supplier candidates; never treat discovery as qualification."


class SearchAdapter(Protocol):
    def search(self, *, query: str, case_id: str) -> list[dict[str, Any]]: ...


def discover(query: str, case_id: str, search: SearchAdapter) -> dict[str, Any]:
    results = search.search(query=query, case_id=case_id)
    return {
        "role": ROLE,
        "responsibility": "Search beyond stored suppliers and preserve claim-level sources.",
        "candidates": results,
        "authority": AUTHORITY,
        "complete": bool(results),
        "limitation": None if results else "No configured search source returned permitted evidence.",
    }
