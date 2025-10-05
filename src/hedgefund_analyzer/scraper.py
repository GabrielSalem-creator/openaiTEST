"""Utilities for scraping hedge fund related information."""

from __future__ import annotations

import time
from dataclasses import dataclass
from typing import Iterable, List

import requests


@dataclass
class ScraperResult:
    """Container for the scraped response of a single query."""

    query: str
    content: str

    def formatted(self) -> str:
        """Return a formatted representation suitable for LLM consumption."""

        header = f"\n=== DATA FROM QUERY: {self.query.upper()} ===\n"
        return f"{header}{self.content}\n"


class ScraperClient:
    """Client responsible for communicating with the scraping API."""

    def __init__(self, api_url: str, headers: dict[str, str] | None = None, timeout: int = 120):
        self.api_url = api_url
        self.headers = headers or {}
        self.timeout = timeout

    def deep_scrape(self, query: str, retries: int = 3, delay: int = 3) -> ScraperResult:
        """Query the Deep-Scraper API and return an aggregated text result."""

        if retries < 1:
            raise ValueError("retries must be at least 1")
        if delay < 0:
            raise ValueError("delay must be non-negative")

        payload = {"query": query}
        last_exception: Exception | None = None

        for attempt in range(1, retries + 1):
            try:
                response = requests.post(
                    self.api_url,
                    headers=self.headers,
                    json=payload,
                    timeout=self.timeout,
                )
                response.raise_for_status()
                result = response.json()
                if isinstance(result, dict):
                    formatted_parts: List[str] = []
                    for key, value in result.items():
                        formatted_parts.append(f"{key.upper()}:\n{value}\n")
                    content = "\n".join(formatted_parts)
                else:
                    content = str(result)

                return ScraperResult(query=query, content=content)
            except Exception as exc:  # noqa: BLE001 - bubble up at the end
                last_exception = exc
                print(f"[Attempt {attempt}] Error: {exc}")
                if attempt < retries:
                    time.sleep(delay)
                else:
                    raise RuntimeError(f"Failed to scrape '{query}' after {retries} attempts") from exc
        # Unreachable return, but keeps type checkers happy.
        raise RuntimeError("Unexpected scraper failure") from last_exception

    def multi_scrape(self, queries: Iterable[str], delay: int = 3, retries: int = 3) -> str:
        """Scrape multiple topics for a broader dataset."""

        if retries < 1:
            raise ValueError("retries must be at least 1")
        if delay < 0:
            raise ValueError("delay must be non-negative")

        query_list = list(queries)
        results: List[str] = []
        for idx, query in enumerate(query_list):
            print(f"🔍 Scraping topic: {query}")
            result = self.deep_scrape(query, retries=retries, delay=delay)
            results.append(result.formatted())
            if delay > 0 and idx < len(query_list) - 1:
                time.sleep(delay)
        return "".join(results)


__all__ = ["ScraperClient", "ScraperResult"]
